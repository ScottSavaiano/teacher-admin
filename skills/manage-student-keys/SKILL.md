---
name: manage-student-keys
description: Guide the educator through OpenRouter key management for the cohort — checking model/guardrail health, rotating a compromised or expiring key, provisioning keys for a new cohort or a mid-year joiner, and diagnosing a student whose mentor has stopped working. Fires on "set up keys for my students," "a student joined, he needs a key," "I need to rotate a key," "a student says his mentor stopped working," "check the guardrail." The educator runs the bundled script in their own terminal and pastes the output back; this skill decides WHICH mode to run, INTERPRETS the result, and knows the platform facts that are easy to get wrong. It never asks for, handles, or stores a management key.
---

# Manage Student Keys

**Last edited:** 2026-07-11 (Cowork — first authored). Bundled scripts: `scripts/provision_student_keys.py`,
`scripts/check-guardrail.sh`, `scripts/roster-example.csv`. Companion doc: `teacher-distribution-checklist.md`.
*Editing convention: see `00-handoff.md` → "Editing conventions."*

## What this skill is

The educator's runbook for the OpenRouter keys that power the three student mentors. It exists so this process does **not**
depend on one person's memory or one person's laptop: a colleague with their own org-admin access can be walked through it
end to end.

**The skill guides and interprets; the educator executes.** The script needs an OpenRouter **management key**, and a
management key can create and delete *every API key in the organization*. There is no scoped or read-only variant. So it is
never pasted into a chat, never handled by an agent, and never stored for a scheduled job — the educator runs the script in
their own terminal, where the key is prompted for and held only in memory.

## When this skill fires

- "Set up keys for my students" / start-of-term cohort provisioning
- "A student just joined — he needs a key" (mid-year joiner)
- "I need to rotate a key" (a key was exposed, or a student left)
- "A student says his mentor stopped working" ← *often a key or allowlist problem; check here first*
- "Check the guardrail" / before distributing anything

## When this skill does NOT fire

- Anything about *Google* access (Docs/Drive/Sheets/Calendar) — that's the installer and the OAuth consent screen, not
  OpenRouter keys.
- Per-session *spend* questions — that's `check-budget` in the student profiles.
- Choosing which models the curriculum uses — that's a model-strategy decision, not key management.

## The method

**1. Work out which mode is needed.** The script (`provision_student_keys.py`, run with no arguments) presents four:

| Situation | Mode |
|---|---|
| Just checking; before distributing; something seems broken | **1. Check only** (changes nothing) |
| A key was exposed, or a student left | **2. Rotate existing** |
| New cohort / everyone should get a fresh key | **3. Rotate + provision new** |
| A student joined mid-year | **4. Provision new only** (leaves other keys alone) |

Ask which situation applies if it isn't clear. Prefer the *narrowest* mode that does the job — mode 4 does not disturb
anyone else's key; mode 3 rotates the whole cohort.

**2. Have the educator run it.** In a terminal, from the skill's `scripts/` directory:

```
python3 provision_student_keys.py
```

It prompts for the management key (hidden), then the roster CSV, the per-key cap, and where to write the new keys. It shows
a plan and asks for confirmation before changing anything.

The roster is the single source of truth — key names are derived from it, so the script works out by itself who already has
a key. **Key names are PSEUDONYMOUS** — `<cohort>-S<nnn>`, never the student's name:

```
Cohort Year,Student First,Student Last
2027,Jane,Doe                          ->  key name: 2027-S001   (PSEUDONYMOUS)
```

This is deliberate. A key name is OpenRouter *account metadata* — it shows in the dashboard, activity feed, and usage
records, and **ZDR does not cover it** (ZDR governs whether a provider retains prompt *content*; the key name is retained
regardless). Naming a key after a minor would put a direct name→research-activity link into a third party's systems. The
script instead writes the name↔pseudonym map to a local `*-roster-map.csv` (mode `0600`) that never leaves the educator's
machine; OpenRouter only ever sees `S001`.

Offer to build or validate the roster CSV from the educator's class list. That part is safe to do here.

**Read-only health + budget check.** `python3 provision_student_keys.py --check` lists the models, the guardrail, and every
existing key **without changing anything** — and it now also (a) verifies **ZDR is actually enforced** on the workspace, and
(b) flags any student **at or near their spend cap**. A cap is a *hard stop*: when a key is exhausted the student cannot use
their mentors at all, including for required work.

**Raise an exhausted key.** `python3 provision_student_keys.py --topup <key-name> --limit <n>` raises one key's credit limit
(school money), refusing if the new limit is at or below what the student has already spent, and re-reading afterward to
confirm the write landed. The alternative — the student continuing on their own OpenRouter key — is in the README's "Bring
your own key" note.

**3. Read the output back and interpret it.** Ask the educator to paste the result. Then:

- **`PASS`** on every row → the keys are capped, the required models work, and non-curriculum models are blocked. Safe to
  distribute.
- **`FAIL: blocked required model(s)`** → the guardrail's **model or provider allowlist** is missing an entry. The student's
  first message would die with an error that *looks like a Hermes bug*. Do not distribute. Required entries:
  - models: `google/gemma-4-26b-a4b-it` · `moonshotai/kimi-k2.6` · `z-ai/glm-5.2`
  - providers: `nextbit` · `siliconflow` · `modelrun` · `io-net`
- **`PARTIAL: unrestricted`** → no guardrail is in effect on that key. The student could switch to an expensive model and
  burn the cap. Fix before distributing.
- **`DRIFT`** in the model check → a model shipped a new version the allowlist doesn't name. The script repairs this
  automatically before creating any key; if the repair fails to stick, it aborts with **no keys created** and the fix has to
  be made in the web UI.

**4. Close the loop.** Update the roster/checklist with who got a key and when. Remind the educator that the output CSV
contains **live secret keys**: it is written `0600`, and it should be deleted once the keys are distributed. Keys go from the
dashboard to the student and nowhere else — never into chat, email, or a doc. Students get the same rule.

## Platform facts that are easy to get wrong

These were established empirically. Do not re-derive them, and do not contradict them without new evidence.

- **A blocked model returns 404, not 403.** The provider allowlist means no permitted provider *serves* the model, so it is
  unroutable rather than forbidden. **Both 403 and 404 mean blocked. Only a 200 means the guardrail is not binding.**
- **You cannot pin an undated model slug.** `allowed_models` claims to accept "slug or canonical_slug", but OpenRouter
  **canonicalises on write** — send `z-ai/glm-5.2`, it stores `z-ai/glm-5.2-20260616`. An allowlist is therefore always
  dated, and the web UI only offers dated entries. This is why drift has to be *detected* rather than prevented.
- **A 200 from a PATCH does not mean the state changed.** Always re-read. The script does.
- **A workspace-DEFAULT guardrail applies to every key in the workspace automatically**, including newly created ones — no
  per-key assignment needed. A *directly assigned* guardrail does not carry to a rotated key.
- **Never add a student to the OpenRouter organization.** Any org member can create their **own uncapped key** billed to the
  org's credit pool, which defeats the per-key budget entirely. A key is a bearer credential — the student needs only the
  key string, not membership. (Orgs also cap at 10 members, so it never scales to a cohort.)
- **Upgrading to a genuinely new model (e.g. `glm-5.3`) needs TWO coordinated changes:** the profiles' `config.yaml` pin
  (republish → students run `hermes profile update`) **and** the guardrail's model allowlist. Doing only the first blocks
  every student.

## For a colleague taking this over

They need, in this order: (1) **org-admin access** to the OpenRouter organization; (2) **their own management key** from
<https://openrouter.ai/settings/management-keys> — never a shared one; (3) this profile installed. Everything else is in
this skill and the bundled scripts. Walk them through **mode 1 (check only)** first — it changes nothing and shows them the
whole picture.

## Boundaries

- **Never ask for, accept, echo, or store a management key or a student API key.** If the educator pastes one, tell them to
  rotate it immediately and do not repeat it back.
- **Never read the output keys CSV.** It contains live secrets. Ask for the *status* lines only.
- **Guide, don't execute.** The educator runs the script; this skill chooses the mode and reads the result.
- **Do not distribute a key that is not `PASS`.** A `FAIL` or `PARTIAL` key will either break on the student's first message
  or leave them unrestricted.
