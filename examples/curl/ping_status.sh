#!/usr/bin/env bash
# 健康检查 / 状态 / 已配置模型(无需模型)
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:5000}"
P="$BASE/zettos/aisdk"

echo "[ping]   (裸响应,无信封)"
curl -s "$P/ping"; echo
echo "[status] (信封)"
curl -s "$P/status"; echo
echo "[list_model_configs]"
curl -s "$P/list_model_configs"; echo
