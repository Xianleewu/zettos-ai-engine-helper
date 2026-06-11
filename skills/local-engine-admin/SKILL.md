---
name: local-engine-admin
description: Inspect, load, and release AI models on a Zettlab device's zettos-ai engine. Use when the user wants to see which local models are loaded, find a model instance_id, load or unload a model, or list available model types. Triggers on "list models", "load model", "unload model", "engine status", "which models are loaded", "加载模型", "释放模型", "查看实例", "引擎状态".
---

# local-engine-admin

管理设备上引擎的模型实例:查看状态、列出可配置类型、加载、释放。

## 前提
- `pip install -e <helper-repo>/sdk` 且 `ZETTOS_AI_BASE_URL` 指向引擎。

## 用法

```bash
python run.py status                       # 列出已加载实例(含 instance_id / model_type / 是否忙)
python run.py list                         # 列出可配置的模型类型 + 显存估算
python run.py load <MODEL_TYPE> [PATH]     # 加载模型(PATH 可省略,引擎用 config 默认)
python run.py release <INSTANCE_ID> ...    # 释放一个或多个实例
```

需要某能力的 `instance_id`(给 local-llm-chat / local-ocr 等)时,先 `status` 找对应 model_type 的实例。
