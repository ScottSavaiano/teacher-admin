---
name: design-teaching-unit
description: Design the teaching UNIT for a single project-arc item — the second level of curriculum scaffolding. Takes an arc item plus its student-action breakdown (from develop-arc-actions) and produces a unit design: objectives, the in-class foundations component, the async topic/methods component, the assignment(s) and the deliverable they produce, the assessment/approval tie-in, the timeline placement, and the explicit boundary between what the EDUCATOR teaches and what the agents do Socratically. Fires when the educator (in teacher-admin) says "design the unit for stage N," "build the teaching unit around the Discipline item," "what do I teach for the gap stages." Produces a draft the educator refines; it stops short of authoring the actual lesson materials (a later skill), and never has an agent write student report/application prose.
---

# Design Teaching Unit

**Last edited:** 2026-08-02 (teacher-admin — reconciled to the as-built 4-level Master Curriculum Sheet schema: teaching now authored as **lesson (level-3) + objective (level-4) sub-rows** beneath each activity, dotted-numeric IDs (`5.1.1`, `5.1.1.1`), the new `Level` / `Lesson / LO title` / `part-of` columns, and the **Sheet-is-structure / Drive-subfolder-is-content** split (each lesson = a subfolder in `Master Curriculum Lessons/`). `Format` + `Assessment/rubric hook` columns dropped — they are files in the lesson subfolder. Level-2 rows are now called **activities**; their rhythm tag is **Mode**. Staged in `build/`, not republished.). Prior — 2026-07-09 (Cowork — first authored). Second of the teacher-admin **teaching-layer** skills (`develop-arc-actions` is the first; a lesson/activity-authoring skill is the third). Framing: `design/workbenches-and-timeline-drive-2026-07-09.md` §7.0 (the three teaching layers).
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

**2. Add the lesson and objective sub-rows.** Beneath each activity that needs teaching (from `develop-arc-actions`), insert its **lessons** and their **learning objectives** as sub-rows in the Master Curriculum Sheet — never rewrite the base activity rows.

- **Lessons** are level-3 rows: ID = the activity ID + one dot (`5.1` → `5.1.1`, `5.1.2`). A lesson is what the educator teaches; it may attach under **any** activity regardless of that activity's **Mode** (a how-to lesson can live under an Explore or Investigate activity, not only a Learn one).
- **Learning objectives** are level-4 rows beneath their lesson (`5.1.1` → `5.1.1.1`). **Design the lesson against its objectives:** define the activity's objectives first, divide them into lessons, then author.
- Set the **`Level`** column on every row (`unit` / `activity` / `lesson` / `objective`) — it is the reliable level key (ID depth differs by block). Put the lesson title or objective statement in **`Lesson / LO title`**. Use **`part-of`** to link a lesson's "Part 2" under a later activity back to its Part-1 ID.
- The teaching columns — **`Classroom foundation` · `Async lesson / activity` · `Assignment`** — live on **lesson rows**, and hold a short summary **plus a link** into that lesson's Drive subfolder (see Output).
- Not every activity gets a lesson; a pure decision/gate activity (e.g. a Consult-mode gate) may have none.

Above each unit's rows, keep a short **unit header**: the objective(s), the milestone/timeline placement (from the workbench note), and prerequisites.

The **agent-vs-educator boundary is already carried by the base `AI's allowed role` column** — the unit complements it (the educator supplies foundations, standards, and the graded approval; the agents personalize and Socratically probe), so do not duplicate what the agents already do.

**3. Honor the invariants.** The human gates placed as the dispatch contract specifies; the three-layer distinction (§ above); the milestone the unit anchors.

## Output

The **Master Curriculum Sheet, grown downward** with lesson + objective sub-rows beneath the item's activities — not a parallel document, and not new rightward columns on the activity row. The Sheet stays canonical for **structure**: which lessons and objectives exist, and their teaching summary.

**Each lesson gets its own subfolder** in the Drive **`Master Curriculum Lessons/`** folder (e.g. `5.1.1-what-is-a-construct/`), holding the lesson's **file or files** — the class script, the async activity, the assignment, the **rubric/assessment**, and any artifact (slides, handout, HTML). The lesson row's teaching cells (`Classroom foundation` · `Async lesson / activity` · `Assignment`) carry a short summary **and a link** to that subfolder. This is why there are no `Format` or `Assessment/rubric hook` columns — format and assessment are **files in the lesson's subfolder**, not Sheet fields.

Presented as a draft the educator refines. For a three-stream item, note whether the streams share one lesson set or get parallel treatments (educator decides).

## Boundaries

- **A draft the educator refines.** Output is a first draft; the educator reviews, revises, and adds detail.
- **Designs the lesson structure, not the materials.** Stops at the lesson + objective rows on the Sheet (titles, objectives, teaching summaries, subfolder links); the actual materials (class script, slides, handouts, activities, rubric) are authored into each lesson's Drive subfolder by the later lesson-authoring step.
- **Keeps the three teaching layers distinct**, and always draws the educator-vs-agent boundary (part G) so the unit complements the agents' Socratic teaching.
- **No fabrication.** Ground the design in the arc, the action breakdown, and the real curriculum mechanisms; flag genuinely open choices as reasoned defaults for the educator.
