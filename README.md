# zettos-ai-engine-helper

**English** | [简体中文](README.zh-CN.md)

The public companion repo for the **zettos-ai-engine** — the local AI inference
engine that ships on Zettlab devices. This repo teaches you how to **use the AI
that already runs on your device**: call it from Python or curl, load your own
models, expose it on your LAN safely, and plug it into Claude Code / Cursor.

> The engine itself is closed-source and runs on your device (default
> `127.0.0.1:5000`). This repo is the open, friendly layer on top of its HTTP API.

## What's inside

| Path | What |
|------|------|
| [`sdk/`](sdk/) | `zettos_ai` — a pip-installable Python client wrapping the full engine API (transport + LLM/OCR/ASR/embeddings/rerank/tasks). 67 tests, 91% coverage. |
| [`examples/`](examples/) | Runnable Python scripts per capability + `curl/` equivalents. |
| [`docs/`](docs/) | [Getting started](docs/getting-started.md) · [API reference](docs/api-reference.md) · [Capabilities](docs/capabilities/) · [Load your model](docs/load-your-model.md) · [LAN access](docs/lan-access.md) · [Troubleshooting](docs/troubleshooting.md) · [HTTP contract](docs/contract/http-contract.md) |
| [`skills/`](skills/) | Claude Code skills (`local-llm-chat`, `local-ocr`, `local-asr`, `local-rag`, `local-engine-admin`). |
| [`mcp-server/`](mcp-server/) | An MCP server exposing the engine to Claude Code / Cursor. |

## Quickstart

```bash
pip install -e ./sdk
export ZETTOS_AI_BASE_URL=http://<DEVICE_IP>:5000   # default http://127.0.0.1:5000

python examples/01_ping_status.py    # no model needed
python examples/07_rerank.py         # no model needed (pure algorithm)
```

```python
from zettos_ai import ZettosAIClient

client = ZettosAIClient()
print(client.ping())                                  # {'status': 'pong', ...}
print(client.llm.chat("<LLM_INSTANCE_ID>", "Hello"))  # local LLM
```

See [docs/getting-started.md](docs/getting-started.md) for the full walkthrough.

## Capabilities

LLM chat & streaming · ASR (speech-to-text) · OCR · text/image/video/caption
embeddings · RAG document split + embed · reranking · async tasks · model
management — all running locally on your device.

## Notes

- The engine API has **no authentication**. Before exposing it on a LAN, read
  [docs/lan-access.md](docs/lan-access.md) (bind to a specific NIC, firewall,
  or prefer an SSH tunnel).
- `source_path` arguments are paths **on the device** (the engine reads files
  locally), not on your client machine.

## License

See [LICENSE](LICENSE).
