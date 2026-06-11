# RAG 文档流程(切分 + 向量 + 重排)

一个最小的本地 RAG 闭环,全部用本地引擎完成:

1. **切分**:把文档切成文本块。
2. **嵌入**:对每个块求向量(入你自己的向量库)。
3. **检索 + 重排**:查询时召回候选,用 `rerank` 融合并拼 prompt。
4. **生成**:把 prompt 交给本地 LLM。

```python
from zettos_ai import ZettosAIClient
client = ZettosAIClient()

# 1+2 入库(同步)
chunks = client.tasks.split_doc("/path/on/device/doc.txt")
vectors = [client.tasks.inference_doc("<RAG_EMB_ID>", c) for c in chunks]
# ... 把 (chunk, vector) 存进你的向量库 ...

# 3 检索后重排(这里用召回结果举例)
reranked = client.reranker.rerank(
    query="用户问题",
    vec_list=[{"text": c, "score": s, "file_id": i} for i, (c, s) in enumerate(hits)],
)

# 4 交给本地 LLM 生成
answer = client.llm.chat("<LLM_ID>", reranked["prompt"])
```

- `split_doc` / `inference_doc` 都是**同步**的(直接返回结果)。
- 向量库本身不在引擎里 —— 引擎只负责切分/嵌入/重排/生成,存储与检索由你的应用决定。
- 示例:`examples/08_rag_doc.py`。
