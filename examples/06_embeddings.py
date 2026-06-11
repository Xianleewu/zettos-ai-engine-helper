#!/usr/bin/env python3
"""06 - 文本向量(embedding)。

返回的是浮点向量(list[float])。

运行:
    python 06_embeddings.py <TEXT_EMBEDDING_INSTANCE_ID> [要嵌入的文本]
"""

from __future__ import annotations

import os
import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    instance_id = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("EMB_INSTANCE_ID", "")
    if not instance_id:
        print("用法: python 06_embeddings.py <TEXT_EMBEDDING_INSTANCE_ID> [文本]")
        return 2
    text = sys.argv[2] if len(sys.argv) > 2 else "私有 NAS 上的本地 AI 推理。"

    client = ZettosAIClient()
    try:
        vector = client.embeddings.text(instance_id, text)
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    print(f"文本: {text}")
    print(f"维度: {len(vector)}")
    print(f"前 8 维: {vector[:8]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
