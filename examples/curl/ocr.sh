#!/usr/bin/env bash
# 图片 OCR。用法: bash ocr.sh <OCR_INSTANCE_ID> <DEVICE_IMAGE_PATH>
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:5000}"
INSTANCE="${1:?用法: bash ocr.sh <OCR_INSTANCE_ID> <DEVICE_IMAGE_PATH>}"
SRC="${2:?缺少设备上的图片路径}"

curl -s -X POST "$BASE/zettos/aisdk/inference" \
  -H 'Content-Type: application/json' \
  -d "{\"instance_id\":\"$INSTANCE\",\"kwargs\":{\"source_path\":\"$SRC\"}}"
echo
