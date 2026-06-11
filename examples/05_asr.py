#!/usr/bin/env python3
"""05 - 音频/视频转写(ASR)。

source_path 是**设备上**的音频或视频文件路径。无音频流时引擎返回空 {}。

运行:
    python 05_asr.py <ASR_INSTANCE_ID> </path/on/device/audio.wav>
"""

from __future__ import annotations

import os
import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    instance_id = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ASR_INSTANCE_ID", "")
    source_path = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("ASR_SOURCE_PATH", "")
    if not instance_id or not source_path:
        print("用法: python 05_asr.py <ASR_INSTANCE_ID> <DEVICE_AUDIO_PATH>")
        return 2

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
