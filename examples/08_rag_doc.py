#!/usr/bin/env python3
"""08 - RAG 文档流程:同步切分文档 + 对每个 chunk 求向量。

split_doc 同步返回文本块列表;inference_doc 同步返回单段文本的向量。
组合起来就是最小的"文档入库"流程(切块 -> 逐块嵌入)。

运行:
    python 08_rag_doc.py <RAG_TEXT_EMBEDDING_INSTANCE_ID> </path/on/device/doc.txt>
"""

from __future__ import annotations

import os
import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    instance_id = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("RAG_INSTANCE_ID", "")
    source_path = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("RAG_SOURCE_PATH", "")
    if not instance_id or not source_path:
        print("用法: python 08_rag_doc.py <RAG_INSTANCE_ID> <DEVICE_DOC_PATH>")
        return 2

    client = ZettosAIClient()
    try:
        chunks = client.tasks.split_doc(source_path)
        print(f"切分得到 {len(chunks)} 个 chunk")
        for i, chunk in enumerate(chunks[:3]):
            vector = client.tasks.inference_doc(instance_id, chunk)
            print(f"  chunk[{i}] 长度={len(chunk)} 字, 向量维度={len(vector)}")
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
