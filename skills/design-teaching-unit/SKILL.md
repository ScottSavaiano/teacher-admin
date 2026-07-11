---
name: design-teaching-unit
description: Design the teaching UNIT for a single project-arc item — the second level of curriculum scaffolding. Takes an arc item plus its student-action breakdown (from develop-arc-actions) and produces a unit design: objectives, the in-class foundations component, the async topic/methods component, the assignment(s) and the deliverable they produce, the assessment/approval tie-in, the timeline placement, and the explicit boundary between what the EDUCATOR teaches and what the agents do Socratically. Fires when the educator (in teacher-admin) says "design the unit for stage N," "build the teaching unit around the Discipline item," "what do I teach for the gap stages." Produces a draft the educator refines; it stops short of authoring the actual lesson materials (a later skill), and never has an agent write student report/application prose.
---

# Design Teaching Unit

**Last edited:** 2026-07-09 (Cowork — first authored). Second of the teacher-admin **teaching-layer** skills (`develop-arc-actions` is the first; a lesson/activity-authoring skill is the third). Framing: `design/workbenches-and-timeline-drive-2026-07-09.md` §7.0 (the three teaching layers).
*Editing convention: see `00-handoff.md` → "Editing conventions."*

## What this skill is

The **second, finer-granularity** curriculum-authoring skill. It takes one arc item — and its student-action breakdown from `develop-arc-actions` — and designs the **teaching unit** around it: the educator's own classroom instruction plus the async materials and assignments that scaffold the student through that item. It produces a draft the educator reviews and refines.

**The three teaching layers this skill must keep distinct** (do not conflate):
1. **Agent Socratic teaching** — the mentor/research agents guiding the student in-conversation at that stage. *Already built into the SOULs/skills; this unit design does not author it, it references it and draws the boundary against it.*
2. **Educator teaching acts** — what THIS skill designs: the educator's classroom foundations + async lessons/activities + assignments, anchored to the arc item.
3. **The milestone/timeline spine** — where this unit sits on the project timeline (the workbench/Calendar), which the unit design records.

## When this skill fires

When the educator wants the **teaching design** for an arc item: "design the unit for Stage 5," "what should I teach in class for the methods-exploration step," "build the assignment set for the gap stages." Typically run *after* `develop-arc-actions` has produced the item's action breakdown.

## When this skill does NOT fire

- No action breakdown exists yet for the item → run `develop-arc-actions` first (this skill consumes its output).
- The educator wants the actual finished materials (slides, handouts, the async activity itself) — that is the later lesson-authoring skill; this skill designs the unit, it does not produce the deliverable materials.
- The request is about the agents' in-conversation behavior — that is the SOULs, not a teaching unit.

## The method (what the skill does)

**1. Read the grounding.** The item's action breakdown (`develop-arc-actions` output in `project-arc-actions-outline`); the canonical arc (`three-stream-architecture-2026-07-06.md`); `program-context.md` (the year/phase, constraints); `cross-agent-obligations.md` + the dispatch contract (what the agents already do at this stage — to draw the boundary); `design/workbenches-and-timeline-drive-2026-07-09.md` (the milestone/timeline placement).

**2. Extend the base table.** Take the item's base table (from `develop-arc-actions`) and **append the unit columns** to each action-row — never rewrite the base columns:

- **Classroom foundation** — what the educator teaches live, cohort-wide, to ground this action (concept, disciplinary framing, worked example).
- **Async lesson / activity** — the self-paced, topic/methods-*specific* piece the student works through outside class, tailored to their project (may be agent-hosted or assigned).
- **Assignment** — the concrete task that drives the student to that row's `Output/outcome`, tied to its `Gate`.
- **Format** — the modality of that row's teaching/deliverable (e.g., lecture, reading, worksheet, async module, discussion, lab, agent-tutored activity, quiz, presentation, poster).
- **Assessment / rubric hook** — what "done/approved" means for that row (the criteria behind the ✓ or ★ in the base `Gate`).

Where a teaching breakdown is **finer than a single action**, add **sub-rows** under it (e.g., 0.1.2.a, 0.1.2.b). Above the table, add a short **unit header**: the objective(s), the milestone/timeline placement (from the workbench note), and prerequisites.

The **agent-vs-educator boundary is already carried by the base `AI's allowed role` column** — the unit complements it (the educator supplies foundations, standards, and the graded approval; the agents personalize and Socratically probe), so do not duplicate what the agents already do.

**3. Honor the invariants.** The human gates placed as the dispatch contract specifies; the three-layer distinction (§ above); the milestone the unit anchors.

## Output

The **base table extended** — the *same* per-item table `develop-arc-actions` produced, grown rightward with the unit columns (and, where needed, downward with sub-rows), plus a short unit header. One growing artifact per arc item, not a parallel document. Presented as a draft the educator refines. For a three-stream item, note whether the streams share one unit or get parallel treatments (educator decides).

## Boundaries

- **A draft the educator refines.** Output is a first draft; the educator reviews, revises, and adds detail.
- **Designs the unit, not the materials.** Stops at the unit design; the actual slides/handouts/activities are the later lesson-authoring skill.
- **Keeps the three teaching layers distinct**, and always draws the educator-vs-agent boundary (part G) so the unit complements the agents' Socratic teaching.
- **No fabrication.** Ground the design in the arc, the action breakdown, and the real curriculum mechanisms; flag genuinely open choices as reasoned defaults for the educator.
