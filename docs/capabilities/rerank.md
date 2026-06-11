# rerank(RAG 重排,纯算法)

`/rerank` 是**纯算法端点,不需要加载任何模型**,任何在跑的引擎都能直接调用。它把
向量召回(`vec_list`)与 BM25 召回(`bm25_list`)用 RRF 融合,选出最相关的若干 chunk,
并拼成一段可直接喂给 LLM 的 prompt。

```python
from zettos_ai import ZettosAIClient
client = ZettosAIClient()

out = client.reranker.rerank(
    query="什么是机器学习?",
    vec_list=[{"text": "机器学习是人工智能的分支。", "score": 0.92, "file_id": 1}],
    bm25_list=[{"text": "监督学习需要标签。", "distance": 0.3, "file_id": 2}],
    model_type=1,
)
print(out["prompt"])   # 拼好的 RAG prompt
print(out["files"])    # 入选 chunk:[{"file_id", "text"}]
```

- `vec_list` 项:`{text, score|cos_sim, file_id}`;`bm25_list` 项:`{text, distance, file_id}`。
- `file_id` 原样回显(保留精度)。缺 `query` → `ModelParamInvalidError`(20004)。
- 真机实测:返回的 prompt 是内置的私有 NAS RAG 模板(中/英自适应)。
- 示例:`examples/07_rerank.py`、`examples/curl/rerank.sh`(无需模型即可跑)。
