#!/usr/bin/env python3
"""local-ocr — OCR an image on the device via the zettos_ai SDK.

Usage:
    python run.py <OCR_INSTANCE_ID> <DEVICE_IMAGE_PATH>
"""

from __future__ import annotations

import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    if len(sys.argv) < 3:
        print("用法: python run.py <OCR_INSTANCE_ID> <DEVICE_IMAGE_PATH>")
        return 2
    instance_id, source_path = sys.argv[1], sys.argv[2]

    client = ZettosAIClient()
    try:
        result = client.ocr.recognize(instance_id, source_path=source_path)
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
