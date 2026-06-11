#!/usr/bin/env python3
"""04 - 图片 OCR。

source_path 是**设备上**的文件路径(引擎在设备本机读取)。

运行:
    python 04_ocr.py <OCR_INSTANCE_ID> </path/on/device/image.png>
"""

from __future__ import annotations

import os
import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    instance_id = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("OCR_INSTANCE_ID", "")
    source_path = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("OCR_SOURCE_PATH", "")
    if not instance_id or not source_path:
        print("用法: python 04_ocr.py <OCR_INSTANCE_ID> <DEVICE_IMAGE_PATH>")
        return 2

    client = ZettosAIClient()
    try:
        result = client.ocr.recognize(instance_id, source_path=source_path)
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    print("OCR 结果:", result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
