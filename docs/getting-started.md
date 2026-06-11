# 5 分钟上手

目标:从你的电脑用几行代码调用设备上正在运行的本地 AI 引擎。

## 前提

- 一台已预装并运行 zettos-ai-engine 的 Zettlab 设备(引擎默认监听设备本机 `127.0.0.1:5000`)。
- 想从**别的机器**访问 → 先开启局域网监听,见 [`lan-access.md`](lan-access.md)。

## 1. 安装 SDK

```bash
git clone <THIS_REPO_URL> zettos-ai-engine-helper
cd zettos-ai-engine-helper
pip install -e ./sdk
```

## 2. 指向你的引擎

```bash
export ZETTOS_AI_BASE_URL=http://<DEVICE_IP>:5000   # 局域网访问
# 或在设备本机上:默认就是 http://127.0.0.1:5000,无需设置
```

## 3. 跑通第一个调用(无需加载模型)

```bash
python examples/01_ping_status.py
python examples/07_rerank.py        # rerank 是纯算法,直接出结果
```

或者直接写代码:

```python
from zettos_ai import ZettosAIClient

client = ZettosAIClient()
print(client.ping())                 # {'status': 'pong', 'timestamp': ...}
print(client.status())               # 已加载的模型实例列表
print(client.management.list_model_configs())   # 可配置的模型类型
```

## 4. 加载模型并推理

```bash
# 加载一个模型(model_path 可省略,引擎按 config 默认查找)
python examples/10_load_model.py ocr

# 用返回的 instance_id 推理
python examples/02_llm_chat.py <LLM_INSTANCE_ID> "你好"
```

换自己的模型见 [`load-your-model.md`](load-your-model.md)。每个能力的用法见
[`capabilities/`](capabilities/),完整端点见 [`api-reference.md`](api-reference.md)。

## 下一步

- 想给 Claude Code / Cursor 接上本地 AI:看 [`../skills/`](../skills/) 和 [`../mcp-server/`](../mcp-server/)。
- 遇到问题:看 [`troubleshooting.md`](troubleshooting.md)。
