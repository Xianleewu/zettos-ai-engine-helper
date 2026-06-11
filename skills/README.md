# Claude Code Skills

把设备上的本地 AI 能力封装成 Claude Code skills,让 agent 直接调用设备的本地推理。

## 安装

这些 skills 依赖本仓库的 `zettos_ai` SDK:

```bash
pip install -e <helper-repo>/sdk
export ZETTOS_AI_BASE_URL=http://<DEVICE_IP>:5000   # 默认 http://127.0.0.1:5000
```

把需要的 skill 目录拷到 `~/.claude/skills/`(或项目 `.claude/skills/`):

```bash
cp -r skills/local-llm-chat ~/.claude/skills/
```

## 可用 skills

| skill | 作用 |
|-------|------|
| `local-llm-chat` | 本地 LLM 对话(含流式) |
| `local-ocr` | 图片 OCR |
| `local-asr` | 音频/视频转写 |
| `local-rag` | 文档切分 + 向量(本地 RAG 入库) |
| `local-engine-admin` | 查看/加载/释放模型实例 |

每个 skill 的 `SKILL.md` 描述触发场景,`run.py` 是基于 SDK 的薄封装。
