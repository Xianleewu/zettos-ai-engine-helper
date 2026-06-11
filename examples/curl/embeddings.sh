#!/usr/bin/env bash
# 文本向量。用法: bash embeddings.sh <TEXT_EMBEDDING_INSTANCE_ID> [文本]
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:5000}"
INSTANCE="${1:?用法: bash embeddings.sh <TEXT_EMBEDDING_INSTANCE_ID> [文本]}"
TEXT="${2:-私有 NAS 上的本地 AI。}"

curl -s -X POST "$BASE/zettos/aisdk/inference" \
  -H 'Content-Type: application/json' \
  -d "{\"instance_id\":\"$INSTANCE\",\"kwargs\":{\"text\":\"$TEXT\"}}"
echo
