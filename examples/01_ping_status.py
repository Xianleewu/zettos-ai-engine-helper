#!/usr/bin/env python3
"""01 - 健康检查 / 状态 / 已配置模型(无需加载任何模型)。

运行:
    ZETTOS_AI_BASE_URL=http://<DEVICE_IP>:5000 python 01_ping_status.py
"""

from __future__ import annotations

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    client = ZettosAIClient()
    try:
        print("ping   :", client.ping())
        print("status :", client.status())
        configs = client.management.list_model_configs()
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    print("可配置模型类型:")
    for cfg in configs:
        print(f"  - {cfg['model_type']:<20} ~{cfg['memory_usage']} MiB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
