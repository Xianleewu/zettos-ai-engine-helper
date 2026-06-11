#!/usr/bin/env python3
"""09 - 异步视频推理(提交即返回,结果走回调)。

视频推理是异步的:提交后引擎立即返回,真正的结果通过你提供的 callback_url 推回。

⚠️ 引擎当前构建不解析 URL 查询串,task_status 轮询拿不到状态(返回 "Missing 'task_id'"),
所以**务必用 callback_url 接收结果**,不要依赖轮询。详见 ../docs/contract/http-contract.md。

运行:
    python 09_inference_video.py <VIDEO_INSTANCE_ID> </path/on/device/video.mp4> [callback_url]
"""

from __future__ import annotations

import os
import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    instance_id = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("VIDEO_INSTANCE_ID", "")
    source_path = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("VIDEO_SOURCE_PATH", "")
    if not instance_id or not source_path:
        print("用法: python 09_inference_video.py <VIDEO_INSTANCE_ID> <DEVICE_VIDEO_PATH> [callback_url]")
        return 2
    callback_url = sys.argv[3] if len(sys.argv) > 3 else None

    client = ZettosAIClient()
    try:
        client.tasks.inference_video(
            instance_id,
            async_tx_id="demo-tx-1",
            source_path=source_path,
            chunk=(0, 10),
            callback_url=callback_url,
        )
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    print("已提交异步视频推理(tx=demo-tx-1)。")
    if callback_url:
        print(f"结果将推送到: {callback_url}")
    else:
        print("未提供 callback_url —— 真机上请提供一个可达的回调地址来接收结果。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
