---
name: grade-batch
description: Pull up one curriculum row (or a whole stage) across ALL students at once, as a grading sheet — who submitted, when, how much, a best-effort evidence signal, a link to open it, and a PASS checkbox per student. Fires on "grade stage 9", "let me approve the gap paragraphs", "who's behind on the lit review", "pull up row 14.3 for everyone", "I need to grade the problem-related RQs". Turns ~110 per-student approval interruptions a week into 3–5 grading sittings. It never evaluates student writing and never writes to a student's workspace.
---

# Grade Batch

**Last edited:** 2026-07-11 (Cowork — first authored). Script: `scripts/grade_batch.py`.
Source of truth: the **Master Curriculum** Sheet (the `Artifact` and `Gate type` columns are what make this possible).
*Editing convention: see `00-handoff.md` → "Editing conventions."*

## Why this exists

52 of the 97 arc actions carry a teacher gate. At 180 students that is **~9,360 approval events** — about **110 a week**,
arriving as interruptions. That is not liveable, and it was invisible until the Master Curriculum table let us sum the Gate
column.

Batching does not reduce the *reading*. It removes the *interruption*. One curriculum row, every student, side by side, in
one sitting.

## When this skill fires

- "Grade stage 9" / "let me approve the gap paragraphs" / "pull up row 14.3 for everyone"
- "Who's behind on the literature review?"
- Any moment the educator wants a **cohort-wide view of one gated action**

## When this skill does NOT fire

- Judging the quality of a student's **writing** — that is the educator's, always (see Boundaries).
- A single student's project → that belongs to the three student agents.
- Keys, guardrails, budget → `manage-student-keys`.

## How to run it

```
python3 scripts/grade_batch.py --row 9.3        # one curriculum row
python3 scripts/grade_batch.py --stage 9        # every gated row in a stage (one tab each)
python3 scripts/grade_batch.py --block PROJECT ACTIVATION
python3 scripts/grade_batch.py --row 9.3 --dry-run   # show what it would grade; create nothing
```

It produces a Google Sheet — **students down the side**, evidence across the top:

| Student | Email | Submitted | Last touched | Words | Evidence (best-effort — verify) | Open | PASS | Note |

The educator ticks **PASS**. Only **gated** rows are gradeable; ungated rows are skipped automatically.

## Two things it will not do

**It does not evaluate student writing.** For a **REVIEWED** gate (the paper prose — gap paragraphs, results sections) the
sheet gives you the evidence and a link, and then stops. You read it. It does not score the prose, rank the drafts, or draft
your feedback. For an **ADVISORY** gate (completion, coverage, QC) the evidence *is* the assessment — that is the whole point
of that class.

**It never writes to a student's workspace.** It reads their shared folder and builds a separate sheet. Nothing flows back.

## Two things that will bite you (both learned the hard way)

**1. A workspace is identified by CONTENT, not by name.** A Drive search for folders named "Social Science Research" matched
a **2021 folder of stock-market tweets** belonging to a former student. Had the tool trusted the name, it would have graded
the wrong folder — or marked that student incomplete because their "workspace" contained none of the right files. A folder
now counts only if it contains the seeded template markers (`project_design.md`, `decisions.md`, …). Collisions are reported
**loudly and skipped**, never graded quietly.

**2. The evidence signal is BEST-EFFORT and must never fail a student on its own.** Locating "the section this row produced"
by keyword-matching the action is fragile. During development it misfired three times — twice reporting work that *existed*
as missing (it wanted the literal word "paragraph" in a student's prose; and it discarded "gap" for being under four
letters). The column is labelled *"best-effort — verify"* for that reason. **`check` means "open it and look", not "they
didn't do it."** The PASS box is always yours.

> **The durable fix is curriculum data, not code.** The master table names the **file** (`Artifact` column) but not the
> **section**. Add a `Section` column to the Master Curriculum and this guessing disappears entirely. Until then, treat the
> signal as a hint.

## Reading the output

- **`present`** — the artifact exists and looks like it contains the right section.
- **`thin`** — it's there but very short. Worth a look.
- **`check`** — the file has content but the section couldn't be located. **Open it.** This is a hint, not a verdict.
- **`—` / not found** — the artifact file isn't in their workspace at all.
- **`no`** under Submitted — nothing to grade yet.

## Boundaries

- **Never score, rank, or summarise a student's paper prose**, and never draft the feedback the educator gives on it.
- **Never write to a student's workspace.** Read-only, always.
- **Never fail a student on the evidence signal alone.** It is a hint; the educator decides.
- **Report collisions and unreadable workspaces loudly.** A silent skip is a student who quietly never gets graded.
