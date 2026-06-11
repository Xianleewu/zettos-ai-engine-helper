#!/usr/bin/env python3
"""03 - LLM 流式对话(SSE,逐 token 输出)。

流式接口要求 prompt 是消息列表 list[dict]([{"role","content"}]),与同步 chat 不同。

运行:
    python 03_llm_stream.py <LLM_INSTANCE_ID> [你的问题]
"""

from __future__ import annotations

import os
import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    instance_id = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LLM_INSTANCE_ID", "")
    if not instance_id:
        print("用法: python 03_llm_stream.py <LLM_INSTANCE_ID> [问题]")
        return 2
    question = sys.argv[2] if len(sys.argv) > 2 else "讲一个关于 NAS 的冷笑话。"
    messages = [{"role": "user", "content": question}]

    client = ZettosAIClient()
    print("问:", question)
    print("答: ", end="", flush=True)
    try:
        for token in client.llm.chat_stream(instance_id, messages):
            print(token, end="", flush=True)
    except ZettosAIError as exc:
        print(f"\nengine error [{exc.code}]: {exc.message}")
        return 1
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
