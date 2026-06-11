---
name: local-llm-chat
description: Chat with the on-device local LLM running on a Zettlab NAS via the zettos-ai engine (fully private/offline). Use when the user wants to query their device's local LLM, run an offline chat or summary, or test the local AI engine's text generation. Triggers on "local LLM", "device chat", "offline model", "本地大模型", "离线对话", "设备上的模型".
---

# local-llm-chat

用设备上的本地 LLM 对话(经 zettos-ai 引擎,数据不出设备)。

## 前提
- `pip install -e <helper-repo>/sdk`
- `export ZETTOS_AI_BASE_URL=http://<DEVICE_IP>:5000`(默认 `127.0.0.1:5000`)
- 设备上已加载一个 LLM 实例(不确定就先用 `local-engine-admin` 查 status / 加载)

## 用法

运行本 skill 目录下的 `run.py`:

```bash
python run.py <LLM_INSTANCE_ID> "你的问题"            # 同步,一次返回
python run.py --stream <LLM_INSTANCE_ID> "你的问题"   # 流式,逐 token
```

若用户没给 instance_id,先用 `local-engine-admin` 的 `status` 找出 model_type 为 `llm` 的实例 id。
