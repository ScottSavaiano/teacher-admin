---
name: free-zdr-monitor
description: Bi-weekly automated check on the OpenRouter free ZDR endpoint pool — tests each free ZDR-verified endpoint for availability (does it 429 immediately?) and capability (does it return content on a substantive ~2K-token prompt, or empty?). Writes a dated markdown report. Activates only via the scheduled cron job `free-zdr-monitor` (configured in the teacher-admin profile's `cron/` directory) — not invoked by hand or in conversation. Exists so the educator gets early signal if the free-tier landscape changes enough to reopen the paid-default decision recorded in `decision-history-and-rationale.md` Section 11.3.
---

# Free ZDR Endpoints Monitor

## What this skill is

This is a **teacher-admin scheduled-task skill**, not a student-facing skill. It fires only via its associated cron job (`build/teacher-admin/cron/free-zdr-monitor.json`), every two weeks. Its purpose: keep the curriculum's free-tier-rejected decision (Section 11.3 of `decision-history-and-rationale.md`) under empirical surveillance, so that if the OpenRouter free-tier landscape genuinely shifts, the educator sees the shift early enough to decide whether to revisit the paid-default strategy.

The 2026-05-24 verification work established that no free model on OpenRouter simultaneously passed the curriculum's privacy + reliability + voice-quality bar. That conclusion is anchored in the empirical state of the free-tier pool *as of that date*. The pool is not static — new providers come online, existing ones change their terms, popularity shifts, and rate-limit ceilings drift. A bi-weekly scan with a consistent test protocol gives the educator a longitudinal record rather than relying on one-shot impressions.

## When this skill fires

**Only via cron, and only after the educator enables it.** Per Hermes distribution-cron convention, the cron job ships disabled. After installing the teacher-admin profile, the educator must explicitly enable it:

```
hermes -p teacher-admin cron enable free-zdr-monitor
```

The default schedule is `0 9 1,15 * *` (standard cron) — fires at 9:00 local time on the 1st and 15th of each month, approximately bi-weekly. Adjust via `hermes -p teacher-admin cron edit free-zdr-monitor` or by editing the cron JSON directly before install.

This skill does NOT fire from conversation. A student asking the project mentor about free models gets answered by the SOUL (and possibly by the `model-escalation` skill); the educator asking about the free-tier landscape in conversation should pull the most recent report from the cron output directory, not re-trigger the scan.

If the educator wants to run the scan on demand (out of cycle — e.g., after seeing an OpenRouter platform announcement), they invoke the cron job manually via `hermes -p teacher-admin cron run free-zdr-monitor`. Hermes records the manual run in the same output directory.

## What this skill does

When the cron fires, this skill:

1. Runs the bundled script `scripts/free_zdr_monitor.py`, which:
   - Pulls `/api/v1/endpoints/zdr` from OpenRouter to get the current ZDR-verified endpoint list.
   - Filters to endpoints with $0 prompt + $0 completion pricing (truly free).
   - For each free ZDR endpoint, performs two test calls:
     - **Short prompt** (one trivial user message) to detect immediate rate-limiting at the request-count layer (Venice / Crucible / Google AI Studio free have shown this pattern in past tests).
     - **Substantive prompt** (~2000-token system prefix + a research-relevant user message) to detect failure modes that only emerge under realistic load (empty completions, slow latency, prompt-truncation behavior).
   - Captures per-endpoint outcomes: success/failure, error code if any, latency, content length, any cached-tokens signal.
   - Builds a dated markdown report with a per-endpoint table and a viable-count summary.
2. Prints the report to stdout (which Hermes cron captures into `~/.hermes/cron/output/free-zdr-monitor/{timestamp}.md`).
3. Summarizes the findings briefly in chat the next time the educator opens the teacher-admin profile, so the educator gets a heads-up without having to remember to check the output directory.

## What this skill does NOT do

- **Change the curriculum's model configuration.** This is a monitoring skill, not an actuating one. It does not edit `config.yaml`, modify allowlists, or commit anything. Any change to the curriculum's model strategy based on the report is a deliberate educator act (revisiting Section 11 of `decision-history-and-rationale.md`, drafting a new `config.yaml` version, running the teacher-admin critique loop).
- **Alert proactively when nothing has changed.** The bi-weekly cadence is by design — the educator gets a report twice a month regardless. If nothing has changed, the report shows that, and the next two weeks of curriculum operations proceed unchanged. A change-detection-and-notify pattern would add complexity for marginal benefit at this scale.
- **Make calls that incur cost.** All test calls are to free endpoints. The educator's OpenRouter pool is not drawn down by this skill's regular operation.

## What the report tells the educator

Three things to read in each bi-weekly report:

1. **The viable-count number** at the top of the summary. If it grew from prior runs, free-tier options have expanded — worth checking which new endpoints qualified. If it dropped, the free-tier landscape has tightened.
2. **The per-endpoint table.** Look at which endpoints moved from "VIABLE" to "NOT VIABLE" or vice versa. A stable provider that suddenly starts 429-ing on short prompts may be facing internal capacity issues; a provider that newly starts returning content under load may have improved their free-tier serving infrastructure.
3. **The cached-tokens column.** If any free endpoint shows non-zero cached tokens on the substantive test, the provider is doing implicit server-side caching — that's the GLM 4.5 Air pattern from the 2026-05-24 work. New endpoints with implicit caching are particularly interesting because they handle realistic mentor session shapes (large stable system prompt + small user messages) much better than non-caching endpoints.

If the report shows multiple newly-viable free endpoints with strong characteristics, the educator may want to revisit whether the curriculum's paid-default strategy still holds. The relevant context lives in `decision-history-and-rationale.md` Section 11.3, which records why free models were rejected during the 2026-05-24 model-strategy lock-in and what would need to change to reopen the decision.

## Status

**Authored 2026-05-24, pending educator review.** First teacher-admin skill drafted; sets the pattern for the other Tier 8 skills enumerated in `hermes-implementation-plan.md` (`bump-distribution-version`, `draft-release-notes`, `tag-and-push-release`, `manage-student-roster`, `aggregate-weekly-digests`, `capture-troubleshooting-entry`, and the planned `monitor-curriculum-models`).
