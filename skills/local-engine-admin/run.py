#!/usr/bin/env python3
"""local-engine-admin — inspect / load / release models via the zettos_ai SDK.

Usage:
    python run.py status
    python run.py list
    python run.py load <MODEL_TYPE> [DEVICE_MODEL_PATH]
    python run.py release <INSTANCE_ID> [INSTANCE_ID ...]
"""

from __future__ import annotations

import sys

from zettos_ai import ZettosAIClient, ZettosAIError


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print("用法: python run.py status|list|load|release ...")
        return 2
    cmd = args[0]
    client = ZettosAIClient()

    try:
        if cmd == "status":
            for info in client.status():
                print(f"{info.instance_id}\t{info.model_type}\tstatus={info.status}")
        elif cmd == "list":
            for cfg in client.management.list_model_configs():
                print(f"{cfg['model_type']:<20} ~{cfg['memory_usage']} MiB")
        elif cmd == "load":
            if len(args) < 2:
                print("用法: python run.py load <MODEL_TYPE> [DEVICE_MODEL_PATH]")
                return 2
            spec = {"model_type": args[1]}
            if len(args) > 2:
                spec["model_path"] = args[2]
            print(client.management.load_model([spec]))
        elif cmd == "release":
            if len(args) < 2:
                print("用法: python run.py release <INSTANCE_ID> ...")
                return 2
            client.management.release_model(args[1:])
            print("released:", args[1:])
        else:
            print(f"未知命令: {cmd}")
            return 2
    except ZettosAIError as exc:
        print(f"engine error [{exc.code}]: {exc.message}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
