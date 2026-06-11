#!/usr/bin/env bash
# RAG rerank(纯算法,无需模型)。用法: bash rerank.sh
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:5000}"

curl -s -X POST "$BASE/zettos/aisdk/rerank" \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "什么是机器学习?",
    "vec_list": [
      {"text": "机器学习是人工智能的一个分支。", "score": 0.92, "file_id": 1},
      {"text": "深度学习使用多层神经网络。", "score": 0.71, "file_id": 2}
    ],
    "bm25_list": [
      {"text": "监督学习需要带标签的数据。", "distance": 0.3, "file_id": 3}
    ],
    "model_type": 1
  }'
echo
