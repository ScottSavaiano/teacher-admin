#!/usr/bin/env python3
"""
grade_batch.py — pull up ONE curriculum row (or a whole stage) across ALL students, at once.

The load problem this solves: 52 gated actions x 180 students = ~9,360 approval events, which as
per-student interruptions is ~110/week and not liveable. Batched into a sheet — one curriculum row,
every student, side by side — it becomes 3-5 grading sittings a week. The reading time is unchanged
and irreducible; the INTERRUPTION overhead goes away.

    python3 grade_batch.py --row 9.3
    python3 grade_batch.py --stage 9
    python3 grade_batch.py --block "PROJECT ACTIVATION" --roster roster.csv

Produces a Google Sheet: students down the side, evidence across the top, a checkbox per student.
You tick. Nothing is written back to a student's workspace, ever.

HOW A STUDENT WORKSPACE IS IDENTIFIED  (read this — it is the part that bites)
-----------------------------------------------------------------------------
NOT by folder name. A Drive search for "Social Science Research" matched a 2021 folder of stock
tweets belonging to a former student — a name collision that would have silently graded the wrong
folder, or marked a student incomplete because their "workspace" had none of the right files.

A folder counts as a workspace ONLY if it contains the seeded template markers (project_design.md,
decisions.md, ...). Content, not name. Anything else is reported as "not a workspace" and skipped
loudly rather than graded quietly.

WHAT IT ASSESSES  (and what it refuses to)
------------------------------------------
It reports EVIDENCE, not a grade on the writing:
    submitted?   does the artifact exist
    last touched when it was last modified
    words        how much is there
    completion   a mechanical signal (file present, section found, non-trivial length)
For ADVISORY-class gates (completion/coverage/QC) that evidence IS the assessment.
For REVIEWED-class gates (the student's paper prose) it is NOT: the sheet links you to the text and
you read it. This tool does not evaluate student writing, and does not draft your feedback on it.
"""

import argparse, csv, io, json, os, re, sys, urllib.error, urllib.parse, urllib.request

MASTER_SHEET_ID = "1UeHrRYf6hR-LM-L7GxpVVS-6HJiHnNBOUape9YUhJJQ"
WORKSPACE_NAME  = "Social Science Research"
# A folder is only a workspace if it has these. (The seeded template's spine.)
MARKERS = {"project_design.md", "decisions.md", "working_paper.md", "project_paper_status.md"}
MIN_MARKERS = 2


# ------------------------------------------------------------------ google
def token():
    p = os.path.expanduser("~/.hermes/google_token.json")
    if not os.path.exists(p):
        sys.exit("No Google token. Authorize teacher-admin's Google Workspace access first.")
    t = json.load(open(p))
    d = urllib.parse.urlencode({"client_id": t["client_id"], "client_secret": t["client_secret"],
                                "refresh_token": t["refresh_token"],
                                "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(t["token_uri"], data=d)))["access_token"]

AT = None
def api(method, url, body=None, raw=False):
    r = urllib.request.Request(url, data=(json.dumps(body).encode() if body else None), method=method)
    r.add_header("Authorization", "Bearer " + AT)
    if body: r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r) as resp:
            return resp.read().decode() if raw else json.load(resp)
    except urllib.error.HTTPError as e:
        return {"__err": e.code, "__body": e.read().decode()[:200]}


# ------------------------------------------------------------------ curriculum
def curriculum():
    r = api("GET", f"https://sheets.googleapis.com/v4/spreadsheets/{MASTER_SHEET_ID}/values/"
                   + urllib.parse.quote("Master Curriculum!A1:Z200"))
    if "__err" in r: sys.exit(f"Cannot read the Master Curriculum sheet: {r}")
    rows = r["values"]; hdr = rows[0]; C = {h: i for i, h in enumerate(hdr)}
    def cell(l, k):
        i = C.get(k, -1)
        return l[i] if 0 <= i < len(l) else ""
    out = []
    for l in rows[1:]:
        if not l or not l[0]: continue
        out.append({
            "id": l[0], "block": cell(l, "Block"), "unit": cell(l, "Unit"),
            "beat": cell(l, "Beat"), "action": cell(l, "Action"),
            "artifact": cell(l, "Artifact (where it lives in the student workspace)"),
            "gate": cell(l, "Gate"), "gate_type": cell(l, "Gate type"),
        })
    return out


def select(rows, args):
    if args.row:   sel = [r for r in rows if r["id"] == args.row]
    elif args.stage: sel = [r for r in rows if r["id"].split(".")[0] == str(args.stage)
                            and not r["id"].startswith(("F.", "R.", "0."))]
    elif args.block: sel = [r for r in rows if r["block"].upper() == args.block.upper()]
    else: sys.exit("Give --row, --stage or --block.")
    sel = [r for r in sel if r["gate"].strip() not in ("—", "-", "")]   # only gated rows are gradeable
    if not sel: sys.exit("No GATED rows matched that selector — nothing to grade.")
    return sel


# ------------------------------------------------------------------ workspaces
def workspaces():
    """Find real student workspaces. BY CONTENT, not by name."""
    q = (f"name='{WORKSPACE_NAME}' and mimeType='application/vnd.google-apps.folder' "
         f"and trashed=false")
    r = api("GET", "https://www.googleapis.com/drive/v3/files?q=" + urllib.parse.quote(q)
            + "&fields=files(id,name,owners(emailAddress,displayName))&pageSize=100")
    found, rejected = [], []
    for f in r.get("files", []):
        kids = api("GET", "https://www.googleapis.com/drive/v3/files?q="
                   + urllib.parse.quote(f"'{f['id']}' in parents and trashed=false")
                   + "&fields=files(id,name,mimeType,modifiedTime,size)&pageSize=200")
        names = {k["name"] for k in kids.get("files", [])}
        owner = (f.get("owners") or [{}])[0]
        rec = {"id": f["id"], "email": owner.get("emailAddress", "?"),
               "name": owner.get("displayName", "?"), "files": kids.get("files", [])}
        if len(MARKERS & names) >= MIN_MARKERS: found.append(rec)
        else: rejected.append(rec)
    return found, rejected


def read_file(files, wanted):
    """Find the artifact file inside a workspace and return (meta, text)."""
    base = re.split(r"[ /(]", wanted.strip())[0].strip()
    for f in files:
        if f["name"].lower() == base.lower():
            txt = api("GET", f"https://www.googleapis.com/drive/v3/files/{f['id']}?alt=media", raw=True)
            return f, (txt if isinstance(txt, str) else "")
    return None, None


# Verbs and glue — they say nothing about WHAT was produced.
STOP_VERB = {"write", "draft", "gather", "check", "review", "plan", "identify", "choose",
             "select", "derive", "consolidate", "assemble", "compile", "narrow", "explore",
             "prepare", "submit", "required", "if", "freeze", "confirm", "test", "run",
             "the", "a", "an", "and", "with", "from", "into", "each", "their", "this",
             "that", "for", "vs", "its", "per", "all", "one"}
# FORMAT words. A student writes a paragraph; they do not write the WORD "paragraph".
# Requiring these to appear in their text is requiring something that never happens —
# which is how a student who HAD done the work got flagged as having skipped it.
STOP_FORM = {"paragraph", "section", "subsection", "statement", "note", "entry", "summary",
             "summaries", "log", "packet", "sheet", "list", "table", "record", "file"}
STOP = STOP_VERB | STOP_FORM

def _norm(s):
    """Hyphens, underscores and case are NOT semantic. 'problem-gap' == 'Topic gap'.

    Learned the hard way: the action said 'problem-gap paragraph', the student's file said
    '## Topic gap'. Unnormalised matching reported 'no section' for a student who had in fact
    written it — i.e. it would have marked completed work as missing, in front of the class.
    """
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower())


def assess(text, action):
    """EVIDENCE, not a judgement of the writing. Mechanical signals only."""
    if text is None: return "—", 0, "not found"
    words = len(text.split())
    if words == 0: return "empty", 0, "file exists but empty"

    hay = _norm(text)
    # length >= 2, NOT >= 4 — 'gap', 'RQ', 'IRB' are the most load-bearing words in the arc
    # and a 4-char floor silently discarded every one of them.
    keys = [w for w in _norm(action).split() if len(w) >= 2 and w not in STOP]
    if not keys:
        hit = True                        # nothing distinctive to look for; fall back to length
    else:
        found = sum(1 for k in keys if k in hay)
        hit = found >= max(1, len(keys) // 2)

    # NOTE ON HONESTY. Locating "the section this row produced" by keyword-matching the action is
    # inherently fragile — it misfired three times during development, twice reporting work that
    # existed as missing. So this signal is BEST-EFFORT and is labelled as such in the sheet. It
    # never fails a student. The PASS checkbox is always the educator's, and "not found" means
    # "look yourself", not "they didn't do it".
    #
    # The durable fix is CURRICULUM DATA, not code: the master table names the FILE (Artifact)
    # but not the SECTION. Add a `Section` column and this guessing disappears.
    if not hit:    return "check", words, "file has content; couldn't locate the section — open it"
    if words < 60: return "thin", words, "looks present but very short"
    return "present", words, "looks present"


# ------------------------------------------------------------------ build
def main():
    global AT
    p = argparse.ArgumentParser(description="Batch-grade one curriculum row (or stage) across all students.")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--row", help="a single curriculum row, e.g. 9.3")
    g.add_argument("--stage", type=int, help="a whole stage, e.g. 9")
    g.add_argument("--block", help="FOUNDATIONS | RECURRING | PROJECT ACTIVATION | CYCLE")
    p.add_argument("--dry-run", action="store_true", help="show what would be graded; create nothing")
    args = p.parse_args()

    AT = token()
    rows = select(curriculum(), args)
    print(f"\n=== GRADING {len(rows)} gated row(s) ===")
    for r in rows:
        print(f"  [{r['id']:<6}] {r['gate_type']:<9} {r['action'][:44]:<44} -> {r['artifact']}")

    found, rejected = workspaces()
    print(f"\n=== STUDENT WORKSPACES ===")
    print(f"  real workspaces: {len(found)}")
    for w in found: print(f"    {w['email']}")
    if rejected:
        print(f"  !! {len(rejected)} folder(s) named '{WORKSPACE_NAME}' are NOT workspaces (no template files) — SKIPPED:")
        for w in rejected: print(f"    {w['email']}  <- name collision, not graded")
    if not found:
        print("\n  No student workspaces yet. Nothing to grade.")
        return
    if args.dry_run:
        print("\n  (dry run — no sheet created)\n"); return

    # one tab per curriculum row
    title = f"GRADING — {args.row or ('Stage '+str(args.stage)) or args.block}"
    ss = api("POST", "https://sheets.googleapis.com/v4/spreadsheets",
             {"properties": {"title": title},
              "sheets": [{"properties": {"title": r["id"], "gridProperties": {"frozenRowCount": 2}}}
                         for r in rows]})
    sid, url = ss["spreadsheetId"], ss["spreadsheetUrl"]
    tabs = {s["properties"]["title"]: s["properties"]["sheetId"] for s in ss["sheets"]}

    for r in rows:
        head = [[f"{r['id']} — {r['action']}"],
                [f"{r['gate_type']} gate · artifact: {r['artifact']} · "
                 + ("EVIDENCE IS THE ASSESSMENT (completion/coverage)" if r["gate_type"] == "ADVISORY"
                    else "YOU READ THE WRITING — the evidence below is not a judgement of it")],
                ["Student", "Email", "Submitted", "Last touched", "Words", "Evidence (best-effort — verify)", "Open", "PASS", "Note"]]
        body = []
        for w in sorted(found, key=lambda x: x["email"]):
            meta, txt = read_file(w["files"], r["artifact"])
            sig, words, why = assess(txt, r["action"])
            body.append([w["name"], w["email"],
                         "yes" if meta else "no",
                         (meta or {}).get("modifiedTime", "")[:16],
                         words, f"{sig} — {why}",
                         f'=HYPERLINK("https://drive.google.com/file/d/{meta["id"]}","open")' if meta else "",
                         False, ""])
        api("PUT", f"https://sheets.googleapis.com/v4/spreadsheets/{sid}/values/"
            + urllib.parse.quote(f"{r['id']}!A1") + "?valueInputOption=USER_ENTERED",
            {"values": head + body})
        t = tabs[r["id"]]
        api("POST", f"https://sheets.googleapis.com/v4/spreadsheets/{sid}:batchUpdate", {"requests": [
            {"repeatCell": {"range": {"sheetId": t, "startRowIndex": 3, "startColumnIndex": 7, "endColumnIndex": 8},
                            "cell": {"dataValidation": {"condition": {"type": "BOOLEAN"}}},
                            "fields": "dataValidation"}},
            {"repeatCell": {"range": {"sheetId": t, "startRowIndex": 2, "endRowIndex": 3},
                            "cell": {"userEnteredFormat": {"textFormat": {"bold": True},
                                     "backgroundColor": {"red": .85, "green": .89, "blue": .95}}},
                            "fields": "userEnteredFormat(textFormat,backgroundColor)"}},
            {"autoResizeDimensions": {"dimensions": {"sheetId": t, "dimension": "COLUMNS",
                                                     "startIndex": 0, "endIndex": 9}}}]})
        print(f"  built tab {r['id']}: {len(body)} students")

    print(f"\nGRADING SHEET: {url}")
    print("  Tick the PASS box per student. Nothing is written back to any student workspace.\n")


if __name__ == "__main__":
    main()
