# zettos-ai-engine-helper

[English](README.md) | **简体中文**

**zettos-ai-engine** 的公开配套仓库 —— 该引擎是随 Zettlab 设备预装的本地 AI 推理引擎。
本仓库教你**如何使用设备上已经在跑的本地 AI**:用 Python 或 curl 调用、加载自己的模型、
安全地把它开放到局域网、以及接入 Claude Code / Cursor。

> 引擎本身闭源,运行在你的设备上(默认 `127.0.0.1:5000`)。本仓库是它 HTTP API 之上
> 开放、友好的一层。

## 仓库内容

| 路径 | 内容 |
|------|------|
| [`sdk/`](sdk/) | `zettos_ai` —— 可 pip 安装的 Python 客户端,封装引擎全部 API(传输 + LLM/OCR/ASR/向量/rerank/异步任务)。67 个测试,91% 覆盖率。 |
| [`examples/`](examples/) | 按能力编号的可运行 Python 脚本 + `curl/` 对照。 |
| [`docs/`](docs/) | [上手](docs/getting-started.md) · [API 参考](docs/api-reference.md) · [能力指南](docs/capabilities/) · [换模型](docs/load-your-model.md) · [局域网访问](docs/lan-access.md) · [排错](docs/troubleshooting.md) · [HTTP 契约](docs/contract/http-contract.md) |
| [`skills/`](skills/) | Claude Code skills(`local-llm-chat`、`local-ocr`、`local-asr`、`local-rag`、`local-engine-admin`)。 |
| [`mcp-server/`](mcp-server/) | 把引擎暴露给 Claude Code / Cursor 的 MCP server。 |

## 快速开始

```bash
pip install -e ./sdk
export ZETTOS_AI_BASE_URL=http://<DEVICE_IP>:5000   # 默认 http://127.0.0.1:5000

python examples/01_ping_status.py    # 无需模型
python examples/07_rerank.py         # 无需模型(纯算法)
```

```python
from zettos_ai import ZettosAIClient

client = ZettosAIClient()
print(client.ping())                                  # {'status': 'pong', ...}
print(client.llm.chat("<LLM_INSTANCE_ID>", "你好"))   # 本地 LLM
```

完整流程见 [docs/getting-started.md](docs/getting-started.md)。

## 能力

LLM 对话与流式 · ASR 语音转写 · OCR · 文本/图片/视频/多模态向量 · RAG 文档切分与嵌入 ·
重排 · 异步任务 · 模型管理 —— 全部在你的设备上本地运行。

## 注意

- 引擎 API **没有鉴权**。开放到局域网前先看 [docs/lan-access.md](docs/lan-access.md)
  (绑指定网卡、配防火墙,或优先用 SSH 隧道)。
- `source_path` 参数是**设备本机**的路径(引擎在设备上读文件),不是你客户端机器的路径。

## 许可证

见 [LICENSE](LICENSE)。
