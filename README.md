# Teacher-admin profile build staging

This folder holds in-progress distribution artifacts for the **teacher-admin Hermes profile** — the educator's own profile, not student-facing. The teacher-admin profile is operational on the educator's machine (per `00-handoff.md` "Infrastructure partially in place"); its custom skills and cron jobs are pending authoring per `hermes-implementation-plan.md` Tier 8.

## Current contents

- `skills/free-zdr-monitor/` — bi-weekly cron skill that scans OpenRouter's free ZDR endpoint pool and reports viable candidates. **Status: drafted 2026-05-24, revised 2026-05-25 per teacher-admin critique, pending educator review.**
- `cron/free-zdr-monitor.json` — the cron job definition that triggers the above. Disabled by default per Hermes distribution-cron convention; the educator enables it post-install. **Status: drafted 2026-05-24, revised 2026-05-25 (cron schedule corrected to `0 9 1,15 * *` — the previous `every 14d at 09:00` string would have been silently dropped by Hermes's `parse_schedule()` function), pending educator review.**

### Post-install: enable the cron

After installing the teacher-admin profile, run:

```
hermes -p teacher-admin cron enable free-zdr-monitor
```

The cron then fires at 9:00 local time on the 1st and 15th of each month. Adjust the schedule via `hermes -p teacher-admin cron edit free-zdr-monitor`. Manual one-off run: `hermes -p teacher-admin cron run free-zdr-monitor`.

## Tier 8 skills still pending

Per the implementation plan, the teacher-admin profile also needs:

- `bump-distribution-version` — version-bump and tag releases across the three distribution repos.
- `draft-release-notes` — draft release notes for a pending bump.
- `tag-and-push-release` — execute the tag + push to GitHub.
- `manage-student-roster` — student key issuance and limit management on OpenRouter.
- `aggregate-weekly-digests` — pull all 60 students' weekly journal entries into one digest for educator review.
- `capture-troubleshooting-entry` — record an incident and its resolution in a structured troubleshooting log.
- `monitor-curriculum-models` — weekly check on the three curriculum models (Haiku 4.5, Opus 4.8, Gemma 4 26B paid) for posture drift (pricing, ZDR-list membership, description-text changes).

## Distribution structure (when ready to ship)

A complete teacher-admin distribution will mirror the project-mentor layout: `SOUL.md`, `config.yaml`, `distribution.yaml`, `skills/`, `cron/`. Each cron job ships disabled per `hermes-platform-primer.md` Section 4 security convention; the educator enables them explicitly via `hermes -p teacher-admin cron enable <job-id>` after install.

The teacher-admin profile's model strategy follows the same cheap-default-plus-deliberate-upgrade shape as the student-facing profiles: **default `moonshotai/kimi-k2.6` with `agent.reasoning_effort: medium`** (Kimi → SiliconFlow fp8 for provider-side caching, ModelRun fallback), the 15 auxiliary slots pinned to Gemma 4 26B, and a deliberate `/model anthropic/claude-opus-4.8` upgrade reserved for the hardest authoring/critique. Changed 2026-07-09 from the retired Opus-4.8-always default (the ~$15-dress-rehearsal lesson). See `decision-history-and-rationale.md` §11.7 (supersedes the §11.1 Opus carve-out).
