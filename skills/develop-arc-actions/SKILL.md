---
name: develop-arc-actions
description: Expand a single project-arc item (an Project Activation step 0.1–0.8, or a Cycle-Template stage 1–25) into the concrete, sequenced series of STUDENT actions, activities, deliverables, and milestones required to complete it — the first level of curriculum scaffolding. Fires when the educator (in teacher-admin) says things like "break stage N into student actions," "what does the student actually do to complete X," "develop the action breakdown for the Discipline unit," or is building out the curriculum arc from `design/project-arc-actions-outline`. Produces a draft the educator refines; it does not invent lessons (that is design-teaching-unit + later skills) and it never crosses the STS writing boundary.
---

# Develop Arc Actions

**Last edited:** 2026-08-02 (teacher-admin — aligned to the as-built Sheet schema: `design-teaching-unit` now **adds lesson + objective sub-rows** beneath each activity (it does not append columns); "continuous beats" → **recurring activities**; added the note distinguishing the authoring-stage groupings from an activity's **Mode** tag. Staged in `build/`, not republished.). Prior — 2026-07-09 (Cowork — first authored). Part of the teacher-admin **teaching-layer buildout** (`design/workbenches-and-timeline-drive-2026-07-09.md` §7.0; `design/project-arc-actions-outline-2026-07-09.md` is the pattern exemplar this skill generalizes).
*Editing convention: see `00-handoff.md` → "Editing conventions."*

## What this skill is

This is the **first of three curriculum-authoring skills**, at the coarsest granularity. It takes ONE item of the project arc and expands it into the concrete series of things a **student** must *do* to complete it — a sub-numbered list of actions, activities, produced deliverables, and milestones. It produces a draft the educator reviews and refines.

The three curriculum-authoring skills, coarse → fine:
1. **`develop-arc-actions` (this skill)** — arc item → student actions/deliverables.
2. **`design-teaching-unit`** — an item + its actions → a teaching-unit design (classroom foundation + async + assignment).
3. *(later)* a lesson/activity-authoring skill → the actual materials.

## The arc it operates on

The canonical arc (source of truth: `design/three-stream-architecture-2026-07-06.md` + the mentor architecture spec §4; enumerated in `design/project-arc-actions-outline-2026-07-09.md`):

- **Phase 0 — Project Activation Sequence** (once, not re-run): 0.1 Discipline · 0.2 Topic · 0.3 Provisional problem + Problem-Related reference stream · 0.4 Methods exploration (Methods-Setup ★) · 0.5 Core+Extension method selection · 0.6 Core/Extension reference streams · 0.7 Three-stream consolidation · 0.8 Freeze.
- **Phase 1 — 25-Stage Cycle Template**, three parallel streams (**T** Problem-Related, **C** Core-Methods, **E** Extension-Methods): planning 1–16 (RQs 2–4, operationalization+dataset-validation 5, lit reviews 6–8, gaps 9–11, paper-structure 12–13, methodology 14, hypotheses 15, proposal/seal 16), IRB 17, execution 18–25 (core 18–21 then extension 22–25: Data, Analysis, Results, Discussion each).

## When this skill fires

When the educator, in the teacher-admin profile, wants the **student-action breakdown** for an arc item: "expand Stage 5," "what are the concrete steps for the gap stages," "develop the actions for 0.4 Methods exploration," "fill in the action outline for the execution stages." Also when systematically building out `project-arc-actions-outline` item by item.

## When this skill does NOT fire

- The educator wants a **teaching unit** (objectives, classroom + async components, assignments) — that is `design-teaching-unit` (the next granularity). This skill stops at *what the student does*, not *how the educator teaches it*.
- The educator wants the actual lesson materials/activities — a later skill.
- The request is about the *agents'* in-conversation Socratic behavior — that lives in the mentor/research SOULs + skills, not here.

## The method (what the skill does)

For the named arc item, produce a sub-numbered action breakdown using the house rhythm and rules below.

**1. Read the grounding first (never expand from memory alone).** Read, for the item:
- `design/three-stream-architecture-2026-07-06.md` + `design/project-arc-actions-outline-2026-07-09.md` — the item's canonical output(s), stream(s), and regime.
- `design/mentor-dispatch-contract.md` + `design/cross-agent-obligations.md` — the mechanisms that apply at that stage (the seven-step execution loop; the research-agent/review-agent handoffs; per-output teacher approval ✓ and the five-question consultation ★; the Stage-5 → Stage-1 bounce; the nine-item reading summaries; the maintain-bibliography DOI verification).
- `design/program-context.md` — constraints and the year/phase the item falls in.

**2. Expand into the house rhythm.** Each mini-unit's sub-actions move through:
- **Learn** — the foundations the student needs before they can act (this is the hook the classroom-foundation unit will later fill; name it, don't author it).
- **Explore** — survey/apply/gather (often a research- or review-agent collaboration).
- **Produce** — the concrete deliverable: the canonical graded output (a paragraph/section the *student* writes), or an ungraded log/artifact, named exactly (e.g., "Dataset Creation Paragraph," "Data Validity Log," "nine-item reading summaries").
- **Verify** — the checkpoint: teacher per-output approval ✓, a five-question consultation ★, a Review-Agent QC audit + student spot-checks, or a DOI/data-validity check. Mark which.

*(These four — Learn / Explore / Produce / Verify — are **authoring-stage groupings** for building the breakdown. They are distinct from an activity's **Mode** tag on the Sheet — Learn / Explore / Investigate / Draft / Consult — which is set per activity row.)*

**3. Honor the invariants.** Every breakdown must:
- Mark the **human gates** (✓ per-output approval, ★ five-question consultation) exactly where the dispatch contract places them.
- Use the **seven-step loop** for the execution stages (18–25): Plan → Teach → Review-plan (Review Agent V7) → Approve (student+teacher) → Execute → Report → QC-audit (Review Agent R11/V5 + student spot-checks).
- Assume the **recurring activities** (weekly journal / STS evidence bank; DOI-verified working bibliography) — note them, don't re-list every time.
- For the **three-stream repeats** (RQs, lit reviews, gaps, core-vs-extension execution), write each stream/stage out **in full and sequentially** (do not collapse to "same pattern") — each may get its own teaching materials downstream.

**4. Keep the layer boundary.** Describe only **what the student does** (actions/deliverables). Do NOT author teaching (classroom lessons, async activities) — only *name* the "Learn" hooks where teaching will attach. That handoff is what `design-teaching-unit` consumes.

## Output — the BASE TABLE

One **table per arc mini-unit**, one **row per sub-action**, with these base columns:

`#` · `Action` · `Output / outcome` · `Owner` · `AI's allowed role` · `Gate`

- **Owner** — whose work it is / who is accountable: **Student** for project work; **Educator** for a teaching/foundation act; the learner for a pure "learn" step.
- **AI's allowed role** — what the agents may do for that row, stated per-action — e.g. "Research agent gathers/executes — disclosed + cited"; "Mentor Socratic assist"; "Review agent QC-audit"; "**None for the prose** — feedback on ideas/structure only"; "Educator teaches; agent may host an async primer". This column carries who-does-what and the AI limit uniformly, so the student-writing boundary simply *falls out of the data* rather than being stated as a rule.
- **Gate** — the checkpoint: ✓ teacher approval · ★ five-question consultation · QC audit · DOI/data-validity check · —.

This is the **base table**. `design-teaching-unit` later **adds lesson + objective sub-rows beneath each activity** (it never rewrites the base action rows). Three-stream sets are expanded in full — each stream its own rows. Presented as a draft the educator refines. The reference instance is `design/project-arc-actions-table-2026-07-09.md`.

## Boundaries

- **A draft the educator refines.** Output is a first draft; the educator reviews, revises, and adds detail.
- **No fabrication.** Ground every action in the canonical arc + the real curriculum mechanisms; where the specifics are genuinely open (e.g., how many disciplines a student surveys), flag them as reasoned defaults for the educator to set, not as canon.
- **Stays in its layer.** Student actions only — not the educator's teaching (Skill 2) and not the agents' Socratic behavior (the SOULs).
