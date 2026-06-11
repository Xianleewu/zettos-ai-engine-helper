#!/usr/bin/env python3
"""10 - 加载模型 / 查看已加载实例。

把一个已经是引擎支持格式(OpenVINO IR / RKNN / RKLLM)的模型加载进引擎。
model_path 可选(省略时引擎按 config 默认路径查找)。详见 ../docs/load-your-model.md。

运行:
    python 10_load_model.py <MODEL_TYPE> [DEVICE_MODEL_PATH]
    # 例如: python 10_load_model.py ocr
"""

from __future__ import annotations

import sys

from zettos_ai import ZettosAIClient, ZettosAIError

VALID_TYPES = (
    "llm", "asr", "ocr", "text_embedding", "image_embedding",
    "video_embedding", "caption_embedding", "rag_text_embedding", "face",
)


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in VALID_TYPES:
        print("用法: python 10_load_model.py <MODEL_TYPE> [DEVICE_MODEL_PATH]")
        print("MODEL_TYPE 取值:", ", ".join(VALID_TYPES))
        return 2
    model_type = sys.argv[1]
    spec = {"model_type": model_type}
    if len(sys.argv) > 2:
        spec["model_path"] = sys.argv[2]

    client = ZettosAIClient()
    try:
        loaded = client.management.load_model([spec])
        print("已加载:", loaded)
        print("当前实例:")
        for info in client.status():
            print(f"  - {info.instance_id} ({info.model_type}) status={info.status}")
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
