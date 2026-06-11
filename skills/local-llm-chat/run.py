#!/usr/bin/env python3
"""local-llm-chat — chat with the device's local LLM via the zettos_ai SDK.

Usage:
    python run.py <LLM_INSTANCE_ID> "<prompt>"
    python run.py --stream <LLM_INSTANCE_ID> "<prompt>"
"""

from __future__ import annotations

import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    args = sys.argv[1:]
    stream = False
    if args and args[0] == "--stream":
        stream = True
        args = args[1:]
    if len(args) < 2:
        print('用法: python run.py [--stream] <LLM_INSTANCE_ID> "<问题>"')
        return 2
    instance_id, prompt = args[0], args[1]

    client = ZettosAIClient()
    try:
        if stream:
            for token in client.llm.chat_stream(instance_id, [{"role": "user", "content": prompt}]):
                print(token, end="", flush=True)
            print()
        else:
            print(client.llm.chat(instance_id, prompt, max_tokens=512))
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
