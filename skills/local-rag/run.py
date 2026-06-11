#!/usr/bin/env python3
"""local-rag — split a document and embed its chunks via the zettos_ai SDK.

Usage:
    python run.py <RAG_INSTANCE_ID> <DEVICE_DOC_PATH>
"""

from __future__ import annotations

import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    if len(sys.argv) < 3:
        print("用法: python run.py <RAG_INSTANCE_ID> <DEVICE_DOC_PATH>")
        return 2
    instance_id, source_path = sys.argv[1], sys.argv[2]

    client = ZettosAIClient()
    try:
        chunks = client.tasks.split_doc(source_path)
        print(f"切分得到 {len(chunks)} 个 chunk")
        for i, chunk in enumerate(chunks):
            vector = client.tasks.inference_doc(instance_id, chunk)
            print(f"  chunk[{i}] 长度={len(chunk)} 字, 向量维度={len(vector)}")
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
