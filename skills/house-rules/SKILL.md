---
name: house-rules
description: Curriculum-document editing conventions for the teacher-admin profile. Fires whenever you are about to edit, write to, or revise any markdown document in the curriculum's working folder (~/Downloads/hermes-curriculum/) — including design/ documents (architecture spec, decision-history, decision-log, implementation plan, platform primer, dispatch contract, program-context), the 00-handoff.md file at the folder root, the dated session records in decisions/, and the staging drafts in build/. Carries the editor identifier this profile must use (`teacher-admin`), the document-level and section-level attribution markers required on substantive edits, and the closed-question retention discipline for open-items catalogues. Status — draft, awaiting first live use.
---

# House Rules — Editing Conventions for Canonical Curriculum Documents

**Last edited:** 2026-05-26 (Cowork — initial draft against the 00-handoff.md "Editing conventions" section)
*This skill's own editing follows the convention it documents.*

## What this skill is

This skill is the operational version of the editing-attribution convention recorded in `~/Downloads/hermes-curriculum/00-handoff.md` under the heading "Editing conventions — attribution markers across the canonical documents." The handoff section is the canonical source; this skill makes the convention discoverable and enforceable from inside the teacher-admin Hermes profile, where the canonical handoff is not automatically read at session start.

The convention exists because the curriculum's documents are edited by multiple agents — Cowork sessions, this teacher-admin profile, the educator directly, occasionally linters — and without attribution markers, an agent reading a changed document cannot tell who shaped its current state. That coordination gap has produced real confusion in the past (teacher-admin inferring "another Hermes profile" because changes appeared with no visible authorship). The convention solves it.

## When this skill fires

Recognition is **situational, based on what file you are about to touch**. Fire when:

- You are about to write to, edit, or substantively revise any markdown file under `~/Downloads/hermes-curriculum/` — including:
  - `00-handoff.md` at the folder root
  - Anything in `design/` (`mentor-architecture-specification.md`, `decision-history-and-rationale.md`, `decision-log.md`, `hermes-implementation-plan.md`, `hermes-platform-primer.md`, `mentor-dispatch-contract.md`, `program-context.md`)
  - Anything in `decisions/` (dated session records)
  - Anything in `build/` that is a markdown file (skill SKILL.md files, draft notes, README markdown)
- You are about to *create* a new markdown document in any of the above locations.
- The user asks you to "update", "revise", "edit", "rewrite", "extend", or "fix" any document at one of those paths.

Do **not** fire on:

- Reads (`read_file`, `cat`, viewing in conversation) — reading a canonical document is not an edit.
- Edits to non-markdown files (`.yaml`, `.py`, `.json`, `.html`) — those are tracked through other mechanisms (git history, code review). The convention applies to markdown documents specifically.
- Edits to files outside the curriculum's working folder.
- Touching the project-mentor profile's `SOUL.md` for any reason — the SOUL is canonical-and-bundled and is deliberately excluded from the attribution convention. If you find yourself about to modify the SOUL, stop and ask the user first.

## What this skill does

When the skill fires, before you begin the edit, do these three things in order:

### Step 1 — Identify yourself with the correct editor identifier

You are the **teacher-admin** profile. Whenever you mark a document under this convention, the editor identifier is `teacher-admin`. The other identifiers in the curriculum's editor list (`Cowork`, `educator`, `linter`) belong to other agents and contexts; do not use them for your own edits.

If you are uncertain whether the change you are about to make is "yours" or "the educator's" — for example, the user is dictating an edit and you are typing it — the convention is that the agent making the file modification is the editor. The educator's role in dictating is captured by the change being made through teacher-admin; the editor identifier reflects the actor that wrote the bytes, not the actor that decided the change.

### Step 2 — Update the document-level "Last edited" line

Every canonical markdown document has a `**Last edited:** YYYY-MM-DD (editor — short summary)` line near the top, under the document title (and under any existing Status or Last verified header, where one exists — those coexist). On every substantive edit, update this line with:

- **Today's date** in `YYYY-MM-DD` format
- **Your editor identifier** (`teacher-admin`)
- **A short summary** of what you are about to change (one phrase, not a sentence — enough that a future reader can scan the line and know what the edit was about)

Example update:

```
**Last edited:** 2026-05-26 (teacher-admin — extended §3 with the alternative-models comparison the educator asked for)
```

If the document does not yet have a "Last edited" line (it predates the convention adoption on 2026-05-26), add one as part of your edit. Place it near the top, after the title and under any existing Status / Last verified line.

### Step 3 — Add a section-level revision marker for substantive changes

If your edit is a substantive change to a specific section — a rewritten paragraph, a new sub-section, a corrected citation, a removed claim, a new operational rule — add an italic one-liner at the end of the revised section:

```
*Revised 2026-05-26 (teacher-admin) — short description of what changed.*
```

The convention here is **mark substantive changes, not every keystroke.** These do NOT need section-level markers:

- Typo fixes
- Cross-reference updates (e.g., bumping a §4.5 to §4.6 after renumbering)
- Formatting normalization
- Small clarifying word choices

These DO need section-level markers:

- A rewritten paragraph that changes the operational rule
- A new sub-section
- A new finding, claim, or constraint added to a section
- A removed claim
- A correction that changes meaning rather than typography

If you are uncertain whether a change is substantive enough to warrant a section-level marker, lean toward marking. False positives are mild clutter; false negatives lose attribution.

## The closed-question retention discipline (related convention)

For documents with an "open items" or "open questions" catalogue — currently the mentor dispatch contract's §11, the design-project skill's Status section, and the 00-handoff's "Open actions" — the rule is: **resolved items are retained with strikethrough and a resolution date**, not deleted. This prevents a future session from reopening a settled question as if undecided.

Format for a resolved item:

```
~~5. **The original open question text.**~~ *Resolved 2026-05-26 (teacher-admin) — short note pointing to where the resolution lives in the document.*
```

The strikethrough plus the dated resolution note is the convention. Deletions are reserved for items retired *without* resolution — when the concern was eliminated by a structural change rather than answered — and those deletions are noted in the document's revision summary.

## Before you edit — checklist

When this skill has fired and you are about to begin the edit, walk this checklist:

1. **Confirm the file path** is one of the paths this skill applies to (curriculum working folder, markdown file, not the SOUL).
2. **Read the document's current "Last edited" line** if one exists. This tells you the prior edit's context and whether your edit is a continuation or a new direction.
3. **Read the relevant section** before changing it. The convention is "edit in place, preserve voice and structure" — large rewrites should be discussed with the educator before you make them.
4. **Make the edit.**
5. **Update the "Last edited" line** at the top with today's date, `teacher-admin` as the editor, and your short summary.
6. **Add a section-level marker** if the edit is substantive (per the rules above).
7. **If the edit resolves an open-items catalogue entry**, apply the closed-question retention discipline (strikethrough + resolution note, not deletion).

## What this skill does NOT do

- **Author the curriculum's content for you.** The skill governs *how* you edit, not *what* you edit. The substantive content decisions are between you and the educator.
- **Enforce the convention on non-curriculum files.** YAML, Python, JSON, and HTML files are tracked through other mechanisms (git history, code review). This skill applies to markdown documents in the curriculum's working folder only.
- **Modify the project-mentor SOUL.** The SOUL is canonical-and-bundled and is excluded from the attribution convention. If a request would have you modify the SOUL, stop and ask the user first — modifying the SOUL has implications for the agent's behavior that this skill is not authorized to absorb.
- **Touch user-owned files outside the working folder.** This skill's scope is the curriculum's working folder (`~/Downloads/hermes-curriculum/`) only.

## Where the convention lives canonically

The canonical source for the editing convention is `~/Downloads/hermes-curriculum/00-handoff.md` under the heading "Editing conventions — attribution markers across the canonical documents." That section is the source of truth. If the convention is ever revised — new editor identifier added, marker format changed, new document scope brought under the rule — the change happens *there* and this skill is updated to match.

If you are ever uncertain about what the convention requires and this skill's body does not give you a clear answer, read the canonical section via `read_file ~/Downloads/hermes-curriculum/00-handoff.md` and find the "Editing conventions" heading.

## The editor identifier list (current)

For reference when reading other documents' attribution markers:

- **`Cowork`** — Claude Cowork session (a Claude agent with filesystem access against the working folder). Typically handles design-document edits and skill drafting when the educator is working through Cowork mode.
- **`teacher-admin`** — this profile. Your identifier on every edit you make.
- **`educator`** — direct hand-edit by the user in a text editor (no agent involved).
- **`linter`** — formatting-only changes from a linter or formatter pass.

If a future agent becomes a regular editor of canonical documents (e.g., a research-agent curating its own skills), a new identifier will be added to this list. Do not invent identifiers; if you encounter an edit that doesn't fit one of the existing identifiers, ask the user.

## Status

**Draft, awaiting first live use.** Authored 2026-05-26 (Cowork) as part of the attribution-convention adoption pass. The skill's behavior has not yet been exercised against a real teacher-admin editing session; the first few times it fires, expect to refine the trigger language (the `description:` field) based on whether it correctly recognizes the cases where editing a curriculum document is about to happen versus the cases where it is not. The skill is `hermes curator pin`-eligible — once it has been exercised and refined, pin it so the curator's idle-stale-archive sweep does not touch it.
