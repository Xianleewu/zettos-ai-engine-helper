#!/usr/bin/env bash
# LLM 同步对话。用法: bash chat.sh <LLM_INSTANCE_ID> [问题]
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:5000}"
INSTANCE="${1:?用法: bash chat.sh <LLM_INSTANCE_ID> [问题]}"
PROMPT="${2:-用一句话介绍你自己。}"

curl -s -X POST "$BASE/zettos/aisdk/inference" \
  -H 'Content-Type: application/json' \
  -d "{\"instance_id\":\"$INSTANCE\",\"kwargs\":{\"prompt\":\"$PROMPT\",\"method\":\"chat\",\"max_tokens\":256}}"
echo
