#!/usr/bin/env bash
# 加载模型(数组体)。用法: bash load_model.sh <MODEL_TYPE> [DEVICE_MODEL_PATH]
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:5000}"
MODEL_TYPE="${1:?用法: bash load_model.sh <MODEL_TYPE> [DEVICE_MODEL_PATH]}"
MODEL_PATH="${2:-}"

if [ -n "$MODEL_PATH" ]; then
  BODY="[{\"model_type\":\"$MODEL_TYPE\",\"model_path\":\"$MODEL_PATH\"}]"
else
  BODY="[{\"model_type\":\"$MODEL_TYPE\"}]"
fi

echo "[load_model]"
curl -s -X POST "$BASE/zettos/aisdk/load_model" -H 'Content-Type: application/json' -d "$BODY"; echo
echo "[status]"
curl -s "$BASE/zettos/aisdk/status"; echo
