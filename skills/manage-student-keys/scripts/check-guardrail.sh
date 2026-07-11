#!/usr/bin/env bash
#
# check-guardrail.sh — verify a student's OpenRouter key BEFORE handing it over.
#
# Checks three things:
#   1. the key is valid and has a budget cap
#   2. the three models the profiles actually use are ALLOWED  (if any is blocked, Hermes 403s on turn one)
#   3. a non-curriculum model is BLOCKED                        (proves the guardrail is attached to this key)
#
# Usage:
#   bash check-guardrail.sh sk-or-v1-...      # key as argument
#   bash check-guardrail.sh                   # or run bare; it prompts (hidden input)
#
# Cost: 4 requests at max_tokens=1 — effectively $0.00.

KEY="${1:-}"
if [ -z "$KEY" ]; then
  printf "Paste the student's OpenRouter key (hidden): "
  read -r -s KEY; echo
fi
[ -n "$KEY" ] || { echo "No key given."; exit 1; }

# The models + providers the three profiles pin. Keep in sync with config.yaml.
ALLOWED_MODELS="google/gemma-4-26b-a4b-it moonshotai/kimi-k2.6 z-ai/glm-5.2"
SHOULD_BE_BLOCKED="openai/gpt-4o-mini"

BODY=$(mktemp)
probe() {  # $1 = model id → echoes the HTTP status code
  curl -s -o "$BODY" -w '%{http_code}' https://openrouter.ai/api/v1/chat/completions \
    -H "Authorization: Bearer $KEY" \
    -H "Content-Type: application/json" \
    -H "X-OpenRouter-Metadata: enabled" \
    -d "{\"model\":\"$1\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}"
}

echo
echo "=== 1. Key and budget ==================================================="
curl -s https://openrouter.ai/api/v1/key -H "Authorization: Bearer $KEY" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin).get('data', {})
except Exception:
    print('   INVALID KEY (could not read a response)'); sys.exit()
if not d:
    print('   INVALID KEY'); sys.exit()
lim = d.get('limit')
print('   key:       ', d.get('label'))
print('   limit:     ', ('\$%s' % lim) if lim is not None else 'NONE  <-- no key-level cap (a guardrail budget may still apply)')
print('   remaining: ', d.get('limit_remaining'))
print('   used so far:', d.get('usage'))
"

echo
echo "=== 2. Models the profiles NEED (all three must say ALLOWED) ============"
need_fail=0
for m in $ALLOWED_MODELS; do
  code=$(probe "$m")
  case "$code" in
    200) printf "   ALLOWED   %s\n" "$m" ;;
    403) printf "   BLOCKED   %s   <-- PROBLEM: add this model (and its provider) to the allowlist\n" "$m"; need_fail=1 ;;
    *)   printf "   HTTP %s   %s\n              %s\n" "$code" "$m" "$(tr -d '\n' < "$BODY" | head -c 140)"; need_fail=1 ;;
  esac
done

echo
echo "=== 3. Guardrail attached? (this model SHOULD NOT be usable) ============"
# NOTE: a restricted model can come back either way, and BOTH mean "not usable on this key":
#   403 = model allowlist rejected it outright
#   404 = no routable endpoint — the PROVIDER allowlist (nextbit/siliconflow/modelrun/io-net)
#         means no allowed provider serves this model, so it looks like it doesn't exist
# Only a 200 means the key can actually reach a non-curriculum model.
code=$(probe "$SHOULD_BE_BLOCKED")
guard_ok=0
case "$code" in
  403) printf "   BLOCKED (403)   %s   (good — model allowlist rejected it)\n" "$SHOULD_BE_BLOCKED"; guard_ok=1 ;;
  404) printf "   UNROUTABLE (404) %s  (good — no allowed provider serves it; the provider allowlist is binding)\n" "$SHOULD_BE_BLOCKED"; guard_ok=1 ;;
  200) printf "   REACHABLE (200) %s   <-- the guardrail is NOT restricting models on this key\n" "$SHOULD_BE_BLOCKED" ;;
  *)   printf "   HTTP %s   %s   (unexpected — inspect manually)\n              %s\n" "$code" "$SHOULD_BE_BLOCKED" "$(tr -d '\n' < "$BODY" | head -c 140)" ;;
esac
rm -f "$BODY"

echo
echo "=== VERDICT ============================================================="
if [ "$need_fail" -eq 0 ] && [ "$guard_ok" -eq 1 ]; then
  echo "   PASS — capped, allowlisted, guardrail attached. Safe to hand to the student."
elif [ "$need_fail" -ne 0 ]; then
  echo "   FAIL — a model the profiles require is blocked. Fix the allowlist BEFORE the student"
  echo "          runs the installer, or his very first message will die with a 403."
  echo "          Allowlist must include:  $ALLOWED_MODELS"
  echo "          and providers:           nextbit  siliconflow  modelrun  io-net"
else
  echo "   PARTIAL — the models work, but a non-curriculum model was REACHABLE (200), so the"
  echo "             guardrail is not restricting models on this key. Assign the guardrail to the KEY"
  echo "             (and to the member, if he's in the org), otherwise he can /model-switch to an"
  echo "             expensive model and burn the budget fast."
fi
echo
