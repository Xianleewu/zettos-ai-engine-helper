# zettos-ai MCP Server

把设备上的本地 AI 引擎暴露成 MCP server,让任何支持 MCP 的客户端(Claude Code、Cursor 等)
直接调用本地推理。复用本仓库的 `zettos_ai` SDK 作传输层。

## 安装

```bash
pip install -e ../sdk      # 先装 SDK(本地依赖)
pip install -e .           # 再装 MCP server(拉取 mcp)
```

## 配置引擎地址

```bash
export ZETTOS_AI_BASE_URL=http://<DEVICE_IP>:5000   # 默认 http://127.0.0.1:5000
```

## 提供的工具

| 工具 | 作用 |
|------|------|
| `engine_status` | 列出已加载的模型实例 |
| `list_model_types` | 列出可配置的模型类型 |
| `load_model` | 加载一个模型 |
| `chat` | 本地 LLM 对话 |
| `ocr` | 图片 OCR |
| `transcribe` | 音频/视频转写 |
| `embed_text` | 文本向量 |
| `rerank` | RAG 重排(无需模型) |

## 在 Claude Code 中注册

加到 `~/.claude.json`(或项目 `.mcp.json`)的 `mcpServers`:

```json
{
  "mcpServers": {
    "zettos-ai": {
      "command": "python",
      "args": ["/abs/path/to/zettos-ai-engine-helper/mcp-server/server.py"],
      "env": { "ZETTOS_AI_BASE_URL": "http://<DEVICE_IP>:5000" }
    }
  }
}
```

## 在 Cursor 中注册

`~/.cursor/mcp.json` 用同样的 `command` / `args` / `env` 结构。

## 本地自测

```bash
python server.py    # stdio transport;客户端通过 stdin/stdout 通信
```
