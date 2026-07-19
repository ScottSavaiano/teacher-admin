#!/usr/bin/env python3
"""
provision_student_keys.py — OpenRouter key management for a cohort.

Run it with no arguments and it asks what you want to do:

    1. Check only                       (models + guardrail + existing keys — changes NOTHING)
    2. Check, then ROTATE existing      (roster students WITH a key: disable it, issue a fresh one)
    3. Check, ROTATE existing + PROVISION new  (everyone on the roster ends with one fresh key)
    4. Check, then PROVISION new only   (students WITHOUT a key get one; existing keys untouched)

Key names are deterministic from the roster, so the script can tell by itself who already has a
key and rotate vs. create accordingly.

    Cohort Year,Student First,Student Last
    2027,Jane,Doe                          ->  key name: 2027-S001   (PSEUDONYMOUS)

PII: THE KEY NAME IS PSEUDONYMOUS, DELIBERATELY.
------------------------------------------------
An earlier version named keys `2027-Jane-Doe`. That put every student's FULL NAME into OpenRouter's
systems — dashboard, activity feed, usage records — linked to their inference activity.

ZDR does NOT cover this. ZDR governs whether the *provider* retains *prompt content*. A key name is
OpenRouter's own account metadata: it is retained regardless, and it is a direct
name -> research-activity linkage for a minor.

So keys are named `<cohort>-S<nnn>`. The name <-> ID mapping is written to the roster-map CSV and
stays on the educator's machine. OpenRouter never learns who S014 is.

WHAT IT ALWAYS DOES FIRST (and why)
-----------------------------------
Before creating any key it checks that the guardrail's model allowlist names the CURRENT version
of every model the profiles use, and repairs it if not. Provisioning is the one moment you already
hold the management key, so this check is free and no credential has to sit on disk for a cron job.

Hard-won facts (verified live 2026-07-11):
  * `allowed_models` documents "slug or canonical_slug", but OpenRouter CANONICALISES ON WRITE:
    send `z-ai/glm-5.2`, it stores `z-ai/glm-5.2-20260616`. You therefore CANNOT pin an undated
    slug — an allowlist is always dated. (The web UI only offers dated entries for this reason.)
  * A 200 from a PATCH does NOT mean the state changed. Every write here is re-read and diffed.
  * A WORKSPACE DEFAULT guardrail applies to every key in the workspace automatically, including
    new ones — no per-key assignment needed. A *directly assigned* guardrail does not.

Requires a MANAGEMENT key (not a normal API key): https://openrouter.ai/settings/management-keys

SECURITY: the output CSV contains LIVE SECRET KEYS. Written 0600. Keep it off shared drives and
out of git; delete it once the keys are distributed.
"""

import argparse
import csv
import getpass
import json
import os
import re
import stat
import sys
import urllib.error
import urllib.request

BASE = "https://openrouter.ai/api/v1"

# What the three profiles pin. Keep in sync with each profile's config.yaml.
REQUIRED_MODELS = [
    "google/gemma-4-26b-a4b-it",
    "moonshotai/kimi-k2.6",
    "z-ai/glm-5.2",
]
REQUIRED_PROVIDERS = ["nextbit", "siliconflow", "modelrun", "io-net"]
# Must NOT be reachable if the guardrail is doing its job.
CONTROL_MODEL = "openai/gpt-4o-mini"


# ----------------------------------------------------------------- http
def api(method, path, token, body=None):
    url = f"{BASE}{path}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw
    except Exception as e:
        return 0, str(e)


def probe_model(student_key, model):
    code, _ = api("POST", "/chat/completions", student_key,
                  {"model": model, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 1})
    return code


def live_canonicals():
    """slug -> current canonical_slug, straight from /models (public endpoint)."""
    code, resp = api("GET", "/models", "")
    if code != 200:
        raise SystemExit(f"Could not read /models (HTTP {code})")
    by = {m["id"]: m for m in resp.get("data", [])}
    return {s: (by[s].get("canonical_slug") or s) if s in by else None for s in REQUIRED_MODELS}


# ----------------------------------------------------------------- roster
def _norm(s):
    return re.sub(r"[^a-z]", "", (s or "").lower())


def read_roster(path):
    wanted = {"cohortyear": "year", "studentfirst": "first", "studentlast": "last"}
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        try:
            header = next(reader)
        except StopIteration:
            raise SystemExit(f"Roster {path} is empty.")
        colmap = {}
        for i, h in enumerate(header):
            k = wanted.get(_norm(h))
            if k:
                colmap[k] = i
        missing = [k for k in ("year", "first", "last") if k not in colmap]
        if missing:
            raise SystemExit(
                f"Roster {path} is missing column(s): {missing}\n"
                f"  Found:    {header}\n"
                f"  Expected: Cohort Year, Student First, Student Last")
        for n, row in enumerate(reader, start=2):
            if not row or not any(c.strip() for c in row):
                continue
            try:
                y, f, l = (row[colmap["year"]].strip(), row[colmap["first"]].strip(),
                           row[colmap["last"]].strip())
            except IndexError:
                print(f"  ! skipping malformed line {n}: {row}")
                continue
            if not (y and f and l):
                print(f"  ! skipping incomplete line {n}: {row}")
                continue
            rows.append({"year": y, "first": f, "last": l})
    # PSEUDONYMOUS key names — never the student's name. Stable per (year, sorted position),
    # so re-running produces the same ID for the same student.
    rows.sort(key=lambda r: (r["year"], r["last"].lower(), r["first"].lower()))
    seq = {}
    for r in rows:
        seq[r["year"]] = seq.get(r["year"], 0) + 1
        r["key_name"] = f"{re.sub(r'[^0-9A-Za-z]', '', r['year'])}-S{seq[r['year']]:03d}"
    return rows


# ----------------------------------------------------------------- guardrail
def get_mgmt_key(args):
    k = getattr(args, "mgmt_key", None) or os.environ.get("OPENROUTER_MANAGEMENT_KEY")
    if not k:
        k = getpass.getpass("Management API key (hidden): ").strip()
    if not k:
        raise SystemExit("No management key provided.")
    return k


def resolve_guardrail(mgmt, name=None):
    code, gl = api("GET", "/guardrails", mgmt)
    if code != 200:
        return None, f"could not list guardrails (HTTP {code})"
    data = gl.get("data", [])
    if name:
        g = next((x for x in data if x.get("name") == name), None)
        return (g, None) if g else (None, f"no guardrail named {name!r}")
    defaults = [x for x in data if str(x.get("name", "")).endswith("Default")]
    if len(defaults) == 1:
        return defaults[0], None
    if not defaults:
        return None, "no workspace-default guardrail found"
    return None, "multiple default guardrails — pass --guardrail NAME"


def check_allowlist(mgmt, args, repair):
    """Compare the guardrail's model allowlist to the LIVE canonical of every required model.
    If `repair`, fix drift and verify the write landed. Returns True if it's safe to proceed."""
    print("\n=== MODEL / GUARDRAIL CHECK ===")
    g, err = resolve_guardrail(mgmt, args.guardrail)
    if not g:
        print(f"  ! {err}")
        return bool(args.force)
    print(f"  guardrail: {g.get('name')!r}")

    # ---- PRIVACY: is Zero Data Retention actually enforced? -------------------------------
    # Student work (gap paragraphs, data, decisions) is sent to third-party inference providers
    # — SiliconFlow, NextBit, ModelRun, io.net — i.e. it leaves Google, leaves the school, and in
    # at least one case leaves the country. ZDR is the control that stops those providers RETAINING
    # it. decision-history §11 records this as enabled on 2026-06-18. TRUST NOTHING: check it.
    zdr = g.get("enforce_zdr")
    if zdr is True:
        print("  ZDR:       ENFORCED — providers may not retain student work")
    elif zdr is False or zdr is None:
        print("  ZDR:       !! NOT ENFORCED !!")
        print("             Student work is being sent to third-party inference providers with no")
        print("             retention guarantee. decision-history §11 says this was enabled")
        print("             2026-06-18. It is not. FIX BEFORE ANY STUDENT USE.")
    else:
        print(f"  ZDR:       {zdr!r} (unexpected value — check the dashboard)")

    provs = list(g.get("allowed_providers") or [])
    miss_p = [p for p in REQUIRED_PROVIDERS if p not in provs] if provs else []
    if provs:
        print(f"  providers: {provs}")
        if miss_p:
            print(f"  !! provider allowlist is MISSING: {', '.join(miss_p)} — students would be blocked.")
    else:
        print("  providers: ALL (unrestricted)")

    allow = list(g.get("allowed_models") or [])
    if not allow:
        print("  !! NO model allowlist — students would be unrestricted on models.")
        return bool(args.force)

    canon = live_canonicals()
    missing = []
    for slug, c in canon.items():
        if c is None:
            print(f"  !! {slug} is no longer offered by OpenRouter.")
            return bool(args.force)
        if c in allow:
            print(f"  ok    {slug:<28} -> {c}")
        else:
            print(f"  DRIFT {slug:<28} -> {c}   (not in the allowlist)")
            missing.append(c)

    if miss_p and not args.force:
        return False
    if not missing:
        print("  IN SYNC — the allowlist covers the current version of every required model.")
        return True

    print("\n  A model shipped a new version the allowlist doesn't name.")
    if not repair:
        print("  (check-only mode — not repairing)")
        return False
    if args.no_auto_sync:
        print("  --no-auto-sync: aborting instead of repairing. No keys created.")
        return False
    if args.dry_run:
        print("  (dry run — would repair, then continue)")
        return True

    print("  Repairing the allowlist before any key is created...")
    code, resp = api("PATCH", f"/guardrails/{g['id']}", mgmt, {"allowed_models": allow + missing})
    if code != 200:
        print(f"  !! PATCH failed (HTTP {code}): {resp}")
        return False
    g2, _ = resolve_guardrail(mgmt, g.get("name"))          # never trust a 200 — re-read
    now = list((g2 or {}).get("allowed_models") or [])
    still = [m for m in missing if m not in now]
    if still:
        print("  !! WRITE DID NOT LAND for: " + ", ".join(still))
        print("     Fix it in the web UI, then re-run. No keys were created.")
        return False
    print("  Repaired and verified.")
    return True


# ----------------------------------------------------------------- actions
def list_keys(mgmt):
    """ALL keys, paginated.

    The API caps `limit` at 100 per page. This program runs three cohorts of sixty — and every
    rotation leaves a disabled key behind — so the key list runs well past 100. Fetching only the
    first page would make the script believe students who already have keys do not, and it would
    happily mint DUPLICATES for them (modes 3 and 4) while silently skipping them (mode 2).
    Paginate, always.
    """
    keys, offset = [], 0
    while True:
        code, kl = api("GET", f"/keys?include_disabled=true&limit=100&offset={offset}", mgmt)
        if code != 200:
            raise SystemExit(f"Could not list keys (HTTP {code}): {kl}")
        page = kl.get("data", [])
        keys.extend(page)
        if len(page) < 100:          # last page
            break
        offset += 100
        if offset > 5000:            # runaway guard
            print("  ! stopped paginating keys at 5000 — check for an API change.")
            break
    return keys


def do_check(args):
    mgmt = get_mgmt_key(args)
    code, _ = api("GET", "/keys?limit=1", mgmt)
    if code == 401:
        raise SystemExit("Management key rejected (401). A normal API key will NOT work here.\n"
                         "Create one at https://openrouter.ai/settings/management-keys")
    if code != 200:
        raise SystemExit(f"Could not reach the API (HTTP {code}).")
    print("\n  Management key OK.")
    check_allowlist(mgmt, args, repair=False)

    print("\n=== EXISTING KEYS ===")
    low = []
    for k in list_keys(mgmt):
        lim, used = k.get("limit"), k.get("usage", 0) or 0
        flag = "  [DISABLED]" if k.get("disabled") else ""
        note = ""
        if lim and not k.get("disabled"):
            pct = used / lim * 100 if lim else 0
            if pct >= 100:
                note = "   <-- EXHAUSTED: this student is LOCKED OUT of their mentors"
                low.append((k.get("name"), used, lim, "exhausted"))
            elif pct >= 80:
                note = f"   <-- {pct:.0f}% used"
                low.append((k.get("name"), used, lim, "low"))
        print(f"  {str(k.get('name')):<30} limit={('$%s' % lim) if lim is not None else 'none':<8}"
              f" used=${used:.2f}{flag}{note}")

    if low:
        print("\n=== STUDENTS AT OR NEAR THEIR CAP ===")
        print("  A key's cap is a HARD STOP — when it is reached the student cannot use their mentors")
        print("  at all, including for required coursework. Two ways forward:")
        print("    1. Raise their limit (school money):")
        print("         python3 provision_student_keys.py --topup <key-name> --limit 25")
        print("    2. They continue on their OWN OpenRouter key — see 'Bring your own key' in the README.")
        print("       Their work stays inside Hermes (journals + logs still captured); their spend and")
        print("       model choice are no longer under your org's guardrail.")
        for n, u, l, st in low:
            print(f"    - {n}: ${u:.2f} of ${l:g} ({st})")
    print("\n  Nothing was changed.\n")


def do_topup(args):
    """Raise an existing key's credit limit. The cap is a spend guard, not a ceiling on ambition —
    when a student hits it they are locked out of required work, so raising it is a normal act."""
    mgmt = get_mgmt_key(args)
    keys = {k.get("name"): k for k in list_keys(mgmt)}
    k = keys.get(args.topup)
    if not k:
        raise SystemExit(f"No key named {args.topup!r}. Run --check to list them.")
    old, used = k.get("limit"), k.get("usage", 0) or 0
    new = args.limit
    print(f"\n  {args.topup}")
    print(f"    used:  ${used:.2f}")
    print(f"    limit: ${old:g}  ->  ${new:g}")
    if new <= used:
        raise SystemExit(f"\n  New limit (${new:g}) is at or below what they have already spent "
                         f"(${used:.2f}) — they would still be locked out. Raise it further.\n")
    if args.dry_run:
        print("\n  (dry run — no change made)\n"); return
    if input("  Proceed? [y/N]: ").strip().lower() not in ("y", "yes"):
        print("  Cancelled.\n"); return
    code, resp = api("PATCH", f"/keys/{k['hash']}", mgmt, {"limit": new})
    if code != 200:
        raise SystemExit(f"  PATCH failed (HTTP {code}): {resp}")
    # never trust a 200 — re-read
    after = {x.get("name"): x for x in list_keys(mgmt)}.get(args.topup, {})
    if after.get("limit") == new:
        print(f"  Raised and verified: ${new:g} (${new - used:.2f} remaining).\n")
    else:
        print(f"  !! WRITE DID NOT LAND — limit still ${after.get('limit')}. Fix in the web UI.\n")


def run(args):
    """Rotate and/or provision, per args.rotate_existing / args.provision_new."""
    mgmt = get_mgmt_key(args)
    roster = read_roster(args.roster)
    existing = {k.get("name"): k for k in list_keys(mgmt) if not k.get("disabled")}

    # ---- plan
    to_rotate, to_create, skipped = [], [], []
    for r in roster:
        has = r["key_name"] in existing
        if has and args.rotate_existing:
            to_rotate.append(r)
        elif has:
            skipped.append((r, "already has a key — left alone"))
        elif args.provision_new:
            to_create.append(r)
        else:
            skipped.append((r, "no key, and provisioning new is off"))

    print("\n=== PLAN ===")
    for r in to_rotate:
        print(f"  ROTATE   {r['key_name']}  (disable old, issue fresh, ${args.limit:g} cap)")
    for r in to_create:
        print(f"  CREATE   {r['key_name']}  (${args.limit:g} cap)")
    for r, why in skipped:
        print(f"  skip     {r['key_name']}  ({why})")
    if not to_rotate and not to_create:
        print("  Nothing to do.\n")
        return
    if args.dry_run:
        print("\n(dry run — no changes made)\n")
        return

    # ---- gate: the allowlist must be right BEFORE we mint anything
    if not check_allowlist(mgmt, args, repair=True):
        raise SystemExit("\nAborted before creating any keys. Fix the guardrail, then re-run.\n")

    if input("\n  Proceed? [y/N]: ").strip().lower() not in ("y", "yes"):
        print("  Cancelled. Nothing changed.\n")
        return

    # ---- rotate: disable the old key first
    if to_rotate:
        print("\n=== DISABLE (rotation) ===")
        for r in to_rotate:
            h = existing[r["key_name"]]["hash"]
            code, _ = api("PATCH", f"/keys/{h}", mgmt, {"disabled": True})
            print(f"  {'disabled' if code == 200 else f'FAILED({code})'}  {r['key_name']}")

    # ---- create
    created = []
    print("\n=== CREATE ===")
    for r in to_rotate + to_create:
        code, resp = api("POST", "/keys", mgmt, {"name": r["key_name"], "limit": args.limit})
        if code not in (200, 201):
            print(f"  FAILED ({code}) {r['key_name']}: {resp}")
            continue
        d = resp.get("data", {})
        if not d.get("key"):
            print(f"  FAILED {r['key_name']}: no key in response")
            continue
        r.update({"api_key": d["key"], "hash": d.get("hash"), "limit": args.limit})
        created.append(r)
        print(f"  created  {r['key_name']:<28} {d['key'][:12]}...{d['key'][-4:]}")

    # ---- assign a NON-default guardrail (a workspace default applies automatically)
    if args.guardrail and created:
        g, err = resolve_guardrail(mgmt, args.guardrail)
        if g and not str(g.get("name", "")).endswith("Default"):
            code, resp = api("POST", f"/guardrails/{g['id']}/assignments/keys", mgmt,
                             {"key_hashes": [r["hash"] for r in created]})
            print(f"\n  guardrail assigned to {resp.get('assigned_count', 0)} key(s)"
                  if code == 200 else f"\n  !! GUARDRAIL ASSIGNMENT FAILED ({code}): {resp}")

    # ---- verify
    if created and not args.no_verify:
        print("\n=== VERIFY (3 required models must work; a control model must be blocked) ===")
        for r in created:
            k = r["api_key"]
            bad = [m for m in REQUIRED_MODELS if probe_model(k, m) != 200]
            ctrl = probe_model(k, CONTROL_MODEL)
            if bad:
                r["status"] = "FAIL: blocked required model(s): " + ", ".join(bad)
            elif ctrl not in (403, 404):     # 404 = provider allowlist makes it unroutable
                r["status"] = f"PARTIAL: unrestricted (control model reachable, HTTP {ctrl})"
            else:
                r["status"] = "PASS"
            print(f"  {r['status']:<52} {r['key_name']}")
    else:
        for r in created:
            r.setdefault("status", "not verified")

    # ---- write the CSV
    if created and args.out:
        out = os.path.expanduser(args.out)
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["cohort_year", "first", "last", "key_name", "api_key", "key_hash",
                        "limit_usd", "status"])
            for r in created:
                w.writerow([r["year"], r["first"], r["last"], r["key_name"], r["api_key"],
                            r["hash"], r["limit"], r.get("status", "")])
        os.chmod(out, stat.S_IRUSR | stat.S_IWUSR)
        print(f"\n  wrote {len(created)} key(s) -> {out}  (mode 0600)")
        print("  !! LIVE SECRET KEYS. Keep off shared drives and out of git; delete once distributed.")

    # the name <-> pseudonym map. The ONLY place the linkage exists. Stays on this machine.
    if created and args.out:
        mp = os.path.expanduser(args.out).replace(".csv", "") + "-roster-map.csv"
        with open(mp, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["key_name (what OpenRouter sees)", "cohort_year", "first", "last"])
            for r in created:
                w.writerow([r["key_name"], r["year"], r["first"], r["last"]])
        os.chmod(mp, stat.S_IRUSR | stat.S_IWUSR)
        print(f"  wrote the name<->pseudonym map -> {mp}  (0600; keep it. OpenRouter never sees names.)")

    n_pass = sum(1 for r in created if r.get("status") == "PASS")
    print(f"\n=== SUMMARY: {n_pass}/{len(created)} key(s) PASS ===")
    if created and n_pass != len(created):
        print("  Do NOT distribute the non-PASS keys.")
        print("   - 'blocked required model' -> the guardrail allowlist is missing a model/provider.")
        print("   - 'unrestricted'           -> no guardrail is in effect on the key.")
    print()


# ----------------------------------------------------------------- menu
def ask(prompt, default=None):
    d = f" [{default}]" if default is not None else ""
    return input(f"{prompt}{d}: ").strip() or (default if default is not None else "")


def interactive(args):
    print("\n" + "=" * 70)
    print("  OpenRouter student keys — what do you want to do?")
    print("=" * 70)
    print("   1. Check only")
    print("      models + guardrail + existing keys. Changes NOTHING.")
    print("   2. Check, then ROTATE existing student keys")
    print("      roster students who already have a key: disable it, issue a fresh one.")
    print("   3. Check, ROTATE existing, and PROVISION new")
    print("      everyone on the roster ends up with one fresh, capped key.")
    print("   4. Check, then PROVISION new only")
    print("      students without a key get one; existing keys are left alone.")
    print("   q. Quit")
    c = ask("\n  Choose", "1")
    if c.lower().startswith("q"):
        return
    if c not in ("1", "2", "3", "4"):
        print("  Not a valid choice.\n")
        return
    if c == "1":
        return do_check(args)

    args.rotate_existing = c in ("2", "3")
    args.provision_new = c in ("3", "4")
    args.roster = os.path.expanduser(ask("  Roster CSV", "roster.csv"))
    if not os.path.exists(args.roster):
        raise SystemExit(f"  No roster at {args.roster}\n")
    args.limit = float(ask("  Credit cap per key (USD)", "15"))
    args.out = os.path.expanduser(ask("  Write new keys to (CONTAINS SECRETS)",
                                      "~/Desktop/student-keys.csv"))
    return run(args)


# ----------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(
        description="OpenRouter student keys: check / rotate / provision. Run with no flags for a menu.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true",
                   help="Read-only: models, guardrail, existing keys, and who is at/near their cap.")
    p.add_argument("--topup", metavar="KEY_NAME",
                   help="Raise an existing key's credit limit (use with --limit). A cap is a hard stop: "
                        "a student who hits it cannot use their mentors at all.")
    p.add_argument("--roster", help="CSV: Cohort Year, Student First, Student Last")
    p.add_argument("--rotate-existing", action="store_true",
                   help="Roster students who already have a key: disable it and issue a fresh one.")
    p.add_argument("--provision-new", action="store_true",
                   help="Roster students without a key: create one.")
    p.add_argument("--limit", type=float, default=15.0, help="Credit cap per key, USD (default 15)")
    p.add_argument("--guardrail", help="Guardrail name (only needed if it is NOT the workspace default)")
    p.add_argument("--out", help="CSV for the new keys (CONTAINS SECRETS; written 0600)")
    p.add_argument("--mgmt-key", help="Management key (else $OPENROUTER_MANAGEMENT_KEY, else prompt)")
    p.add_argument("--no-verify", action="store_true", help="Skip the post-create verification probes")
    p.add_argument("--no-auto-sync", action="store_true",
                   help="Abort on allowlist drift instead of repairing it")
    p.add_argument("--force", action="store_true",
                   help="Create keys even if the guardrail can't be verified (NOT recommended)")
    p.add_argument("--dry-run", action="store_true", help="Show the plan; change nothing")
    args = p.parse_args()

    if args.check:
        return do_check(args)
    if args.topup:
        return do_topup(args)
    if args.roster and (args.rotate_existing or args.provision_new):
        return run(args)
    if args.roster:
        p.error("--roster needs --rotate-existing and/or --provision-new (or run with no flags for the menu).")
    return interactive(args)


if __name__ == "__main__":
    main()
