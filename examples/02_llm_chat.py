#!/usr/bin/env python3
"""02 - LLM 同步对话。

前提:已加载一个 LLM 模型,把它的 instance_id 作为第一个参数传入
(或设置环境变量 LLM_INSTANCE_ID)。

运行:
    python 02_llm_chat.py <LLM_INSTANCE_ID> [你的问题]
"""

from __future__ import annotations

import os
import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    instance_id = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LLM_INSTANCE_ID", "")
    if not instance_id:
        print("用法: python 02_llm_chat.py <LLM_INSTANCE_ID> [问题]")
        return 2
    prompt = sys.argv[2] if len(sys.argv) > 2 else "用一句话介绍你自己。"

    client = ZettosAIClient()
    try:
        reply = client.llm.chat(instance_id, prompt, max_tokens=256)
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    print("问:", prompt)
    print("答:", reply)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
