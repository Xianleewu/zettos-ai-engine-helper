#!/usr/bin/env python3
"""local-asr — transcribe audio/video on the device via the zettos_ai SDK.

Usage:
    python run.py <ASR_INSTANCE_ID> <DEVICE_MEDIA_PATH>
"""

from __future__ import annotations

import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    if len(sys.argv) < 3:
        print("用法: python run.py <ASR_INSTANCE_ID> <DEVICE_MEDIA_PATH>")
        return 2
    instance_id, source_path = sys.argv[1], sys.argv[2]

    client = ZettosAIClient()
    try:
        result = client.asr.transcribe(instance_id, source_path=source_path, word_timestamp=True)
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    if not result:
        print("(空结果:文件无音频流或格式不支持)")
        return 0
    print("文本:", result.get("text"))
    print("分段数:", len(result.get("segments", [])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
