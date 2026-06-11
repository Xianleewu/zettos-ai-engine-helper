#!/usr/bin/env bash
# LLM 流式对话(SSE)。用法: bash chat_stream.sh <LLM_INSTANCE_ID> [问题]
# 注意 prompt 是消息数组 list[dict],与同步 chat 不同。
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:5000}"
INSTANCE="${1:?用法: bash chat_stream.sh <LLM_INSTANCE_ID> [问题]}"
PROMPT="${2:-讲个冷笑话。}"

# -N 关闭缓冲,实时打印 SSE 事件(event: ready / data:{"v":...} / finish / close)
curl -sN -X POST "$BASE/zettos/aisdk/chat_stream" \
  -H 'Content-Type: application/json' \
  -d "{\"instance_id\":\"$INSTANCE\",\"kwargs\":{\"prompt\":[{\"role\":\"user\",\"content\":\"$PROMPT\"}],\"temperature\":0.7}}"
