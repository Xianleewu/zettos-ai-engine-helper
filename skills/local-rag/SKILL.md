---
name: local-rag
description: Build a local RAG index by splitting a document and embedding its chunks using the on-device engine (private/offline). Use when the user wants to chunk and embed a document for retrieval, prepare files for local RAG, or test the engine's doc-split + embedding pipeline. Triggers on "RAG", "embed document", "chunk and embed", "index this doc", "文档切分", "本地知识库", "向量化文档".
---

# local-rag

用设备上的引擎把文档切块并求向量(本地 RAG 入库的前两步,数据不出设备)。

## 前提
- `pip install -e <helper-repo>/sdk` 且 `ZETTOS_AI_BASE_URL` 指向引擎。
- 设备上已加载 `rag_text_embedding` 实例(用 `local-engine-admin` 查/加载)。
- 文档在**设备本机**路径上。

## 用法

```bash
python run.py <RAG_INSTANCE_ID> </path/on/device/doc.txt>
```

输出每个 chunk 的长度与向量维度。把 (chunk, vector) 存进你自己的向量库即可;
检索时再配合 `rerank` 与 `local-llm-chat` 完成问答。
