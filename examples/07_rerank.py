#!/usr/bin/env python3
"""07 - RAG rerank(纯算法,无需加载任何模型)。

把向量召回结果(vec_list)与 BM25 召回结果(bm25_list)做 RRF 融合,返回拼好的
prompt 和入选 chunk。这是个纯算法端点,任何引擎实例都能直接调用。

运行:
    ZETTOS_AI_BASE_URL=http://<DEVICE_IP>:5000 python 07_rerank.py
"""

from __future__ import annotations

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    client = ZettosAIClient()
    try:
        result = client.reranker.rerank(
            query="什么是机器学习?",
            vec_list=[
                {"text": "机器学习是人工智能的一个分支,让系统从数据中学习。", "score": 0.92, "file_id": 1},
                {"text": "深度学习使用多层神经网络。", "score": 0.71, "file_id": 2},
            ],
            bm25_list=[
                {"text": "监督学习需要带标签的训练数据。", "distance": 0.3, "file_id": 3},
            ],
            model_type=1,
        )
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    print("入选 chunk:")
    for f in result.get("files", []):
        print(f"  - file_id={f.get('file_id')}: {f.get('text')}")
    print("\n拼好的 prompt(前 200 字):")
    print(result.get("prompt", "")[:200], "...")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
