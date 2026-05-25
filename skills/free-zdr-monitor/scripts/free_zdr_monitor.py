#!/usr/bin/env python3
"""Free-ZDR endpoint bi-weekly monitor — test all OpenRouter free ZDR endpoints
for availability, capability, and latency. Writes a dated markdown report.

Pulls the live ZDR endpoint list from /api/v1/endpoints/zdr, filters to
endpoints with $0 prompt + $0 completion pricing, then runs a two-call test
on each: (1) a short prompt to detect immediate rate-limiting, (2) if the
short prompt succeeded, a substantive ~2000-token prompt to detect failure
modes that only emerge under realistic load (empty completions, slow latency).

Output:
- Stdout: the markdown report (captured by Hermes cron output)
- Optional: writes a copy to a path passed as the first CLI argument.

The skill's SKILL.md tells the agent to summarize the findings in chat so the
educator gets a heads-up at the next conversation.

Read by: build/teacher-admin/skills/free-zdr-monitor/SKILL.md
Scheduled by: build/teacher-admin/cron/free-zdr-monitor.json
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import date

ENDPOINTS_URL = "https://openrouter.ai/api/v1/endpoints/zdr"
COMPLETIONS_URL = "https://openrouter.ai/api/v1/chat/completions"

# Substantive prompt — ~2000 tokens of realistic mentor-style content. Above the
# Anthropic 1024-token cache minimum and light enough that most free endpoints
# can handle it if they're working at all.
SUBSTANTIVE_PREFIX = (
    "You are a research mentor for an advanced high school social science research student. "
    "You guide research-question development, gap identification, methodology framing, "
    "paper structure, and reference article selection. You commit to: not flattering work "
    "that has not earned validation; asking the next useful question rather than supplying "
    "the next sentence; reading the student's workspace files at session start; maintaining "
    "the demonstration-versus-production integrity boundary; respecting the student's agency "
    "in major project decisions. Your standards are Regenerrific - research engaged with a "
    "real-world problem, methodologically sophisticated, defensible to a competent reader. "
) * 8

# Sanity assertion: ensure the prefix is genuinely substantive. ~6500 chars
# is roughly 1600-2000 tokens depending on the tokenizer — well above
# Anthropic's 1024-token cache minimum and substantial enough to trip
# realistic-load failure modes that emerge on free endpoints.
assert len(SUBSTANTIVE_PREFIX) >= 5000, (
    f"SUBSTANTIVE_PREFIX shrunk below the realistic-load threshold "
    f"(len={len(SUBSTANTIVE_PREFIX)}). Check the multiplier on the "
    f"prefix definition."
)

SHORT_USER = "Brief test: respond with exactly the word OK."
LONG_USER = "Tell me in two sentences what a research gap is."


def _post(api_key: str, model_id: str, messages: list, max_tokens: int = 80, timeout: int = 20) -> dict:
    payload = {
        "model": model_id,
        "messages": messages,
        "max_tokens": max_tokens,
        "usage": {"include": True},
    }
    req = urllib.request.Request(
        COMPLETIONS_URL,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"error": True, "code": e.code, "body": e.read().decode()[:200]}
    except Exception as e:
        return {"error": True, "code": type(e).__name__, "body": str(e)[:200]}


def _get(api_key: str, url: str, max_retries: int = 3) -> dict:
    """GET with simple exponential backoff on transient rate-limit/server errors."""
    last_exc: Exception = RuntimeError("unreachable")
    for attempt in range(max_retries):
        req = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "hermes-research-curriculum/0.2.0 (free-zdr-monitor)",
                "HTTP-Referer": "https://github.com/ScottSavaiano/teacher-admin",
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            last_exc = e
            if e.code in (429, 500, 502, 503, 504) and attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # 1s, 2s, 4s
                continue
            raise
        except Exception as e:
            last_exc = e
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise
    raise last_exc


def _short_test(api_key: str, model_id: str) -> dict:
    """One-call availability check with a trivial prompt."""
    t0 = time.time()
    body = _post(api_key, model_id, [{"role": "user", "content": SHORT_USER}], max_tokens=20)
    dt = time.time() - t0
    if body.get("error"):
        return {"ok": False, "code": body.get("code"), "body_excerpt": body.get("body", "")[:120], "latency_s": round(dt, 1)}
    content = body.get("choices", [{}])[0].get("message", {}).get("content", "") or ""
    return {"ok": True, "latency_s": round(dt, 1), "content_chars": len(content), "content_excerpt": content[:60]}


def _substantive_test(api_key: str, model_id: str) -> dict:
    """Two-call capability check with a substantive prompt — does the model return content under realistic load?"""
    t0 = time.time()
    body = _post(
        api_key, model_id,
        [{"role": "system", "content": SUBSTANTIVE_PREFIX}, {"role": "user", "content": LONG_USER}],
        max_tokens=120,
    )
    dt = time.time() - t0
    if body.get("error"):
        return {"ok": False, "code": body.get("code"), "body_excerpt": body.get("body", "")[:120], "latency_s": round(dt, 1)}
    msg = body.get("choices", [{}])[0].get("message", {})
    content = msg.get("content", "") or ""
    usage = body.get("usage", {}) or {}
    p = usage.get("prompt_tokens_details") or {}
    return {
        "ok": True,
        "latency_s": round(dt, 1),
        "content_chars": len(content),
        "content_excerpt": content[:80],
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "cached_tokens": p.get("cached_tokens", 0) or 0,
    }


def _build_report(api_key: str) -> str:
    today = date.today().isoformat()
    out_lines: list = []
    out_lines.append(f"# Free ZDR Endpoints Monitor — {today}")
    out_lines.append("")
    out_lines.append("Bi-weekly automated check on the OpenRouter free ZDR endpoint pool.")
    out_lines.append("Tests availability (trivial prompt) and capability (substantive ~2K-token prompt).")
    out_lines.append("")

    # Pull live ZDR endpoints
    try:
        zdr_payload = _get(api_key, ENDPOINTS_URL)
    except Exception as e:
        out_lines.append(f"**ERROR:** could not fetch ZDR endpoint list — {type(e).__name__}: {e}")
        return "\n".join(out_lines)

    endpoints = zdr_payload.get("data", []) or []
    # Filter to free (prompt=0 AND completion=0)
    free_endpoints = []
    for ep in endpoints:
        p = ep.get("pricing", {}) or {}
        try:
            if float(p.get("prompt", 1)) == 0 and float(p.get("completion", 1)) == 0:
                free_endpoints.append(ep)
        except Exception:
            continue

    out_lines.append(f"**Total ZDR endpoints today:** {len(endpoints)}")
    out_lines.append(f"**Of which truly free (prompt=$0 AND completion=$0):** {len(free_endpoints)}")
    out_lines.append("")

    if not free_endpoints:
        out_lines.append("No free ZDR endpoints found. Either OpenRouter's ZDR list has shifted")
        out_lines.append("away from free options, or the filter logic needs refinement.")
        return "\n".join(out_lines)

    # Test each free ZDR endpoint
    out_lines.append("## Per-endpoint results")
    out_lines.append("")
    out_lines.append("| Model | Provider | Quant | Ctx | Short-prompt | Substantive | Verdict |")
    out_lines.append("| --- | --- | --- | --- | --- | --- | --- |")

    viable_count = 0
    for ep in free_endpoints:
        model_id = ep.get("model_id", "?")
        provider = ep.get("provider_name", "?")
        quant = ep.get("quantization", "?") or "?"
        ctx = ep.get("context_length", 0) or 0

        short_r = _short_test(api_key, model_id)
        time.sleep(1)

        if not short_r["ok"]:
            verdict = f"NOT VIABLE — short-prompt {short_r.get('code')}"
            short_cell = f"FAIL {short_r.get('code')} ({short_r['latency_s']}s)"
            sub_cell = "(skipped)"
        else:
            short_cell = f"OK ({short_r['latency_s']}s, {short_r['content_chars']} chars)"
            time.sleep(1)
            sub_r = _substantive_test(api_key, model_id)
            if not sub_r["ok"]:
                verdict = f"PARTIAL — substantive {sub_r.get('code')}"
                sub_cell = f"FAIL {sub_r.get('code')} ({sub_r['latency_s']}s)"
            else:
                cached = sub_r["cached_tokens"]
                cache_note = f" [{cached} cached]" if cached > 0 else ""
                sub_cell = f"OK ({sub_r['latency_s']}s, {sub_r['content_chars']} chars{cache_note})"
                if sub_r["content_chars"] == 0:
                    verdict = "NOT VIABLE — empty completion under load"
                else:
                    verdict = "VIABLE"
                    viable_count += 1
        out_lines.append(f"| `{model_id}` | {provider} | {quant} | {ctx:,} | {short_cell} | {sub_cell} | {verdict} |")
        time.sleep(1)

    out_lines.append("")
    out_lines.append("## Summary line")
    out_lines.append("")
    out_lines.append(f"- Total ZDR endpoints today: **{len(endpoints)}**")
    out_lines.append(f"- Free ZDR endpoints today: **{len(free_endpoints)}**")
    out_lines.append(f"- Of which viable (passed both checks): **{viable_count}**")
    out_lines.append("")
    out_lines.append("Interpretation is left to the educator. The bi-weekly cadence produces a longitudinal")
    out_lines.append("record; comparing this run's table to the previous run's table surfaces drift in either")
    out_lines.append("direction. Relevant canonical context for any decision about whether the landscape has")
    out_lines.append("shifted enough to reopen the paid-default strategy lives in")
    out_lines.append("`decision-history-and-rationale.md` Section 11.3.")

    return "\n".join(out_lines)


def main() -> int:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("ERROR: OPENROUTER_API_KEY is not set in the environment.", file=sys.stderr)
        return 1

    report = _build_report(api_key)

    # Stdout — Hermes cron captures this
    print(report)

    # Optional: also write to a file path passed on the CLI
    if len(sys.argv) > 1:
        out_path = sys.argv[1]
        try:
            with open(out_path, "w") as f:
                f.write(report)
            print(f"\n(Report also written to: {out_path})")
        except Exception as e:
            print(f"\n(Could not write to {out_path}: {e})", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
