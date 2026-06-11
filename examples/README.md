# 示例脚本

按能力编号的可运行 Python 示例,全部基于本仓库的 `zettos_ai` SDK。每个 `examples/curl/`
下有等价的 curl 版本,供不写 Python 的用户参考。

## 准备

```bash
# 1. 安装 SDK(从仓库根)
pip install -e ./sdk

# 2. 指向你设备上的引擎(默认 http://127.0.0.1:5000)
export ZETTOS_AI_BASE_URL=http://<DEVICE_IP>:5000
```

> 引擎默认只监听 `127.0.0.1`。从别的机器访问要先开启局域网监听,见
> [`../docs/lan-access.md`](../docs/lan-access.md)。

## 运行

```bash
python examples/01_ping_status.py                       # 无需模型
python examples/07_rerank.py                            # 无需模型(纯算法)
python examples/02_llm_chat.py <LLM_INSTANCE_ID>        # 需先加载 LLM
python examples/04_ocr.py <OCR_INSTANCE_ID> <IMG_PATH>  # 需先加载 OCR
```

大多数推理示例要求对应模型已加载。先用 `10_load_model.py` 加载,或看
[`../docs/load-your-model.md`](../docs/load-your-model.md)。`instance_id` 可用命令行参数传入,
也可用对应环境变量(见每个脚本顶部说明)。

| 脚本 | 能力 | 需要模型 |
|------|------|----------|
| `01_ping_status.py` | 健康/状态/已配置模型 | 否 |
| `02_llm_chat.py` | LLM 同步对话 | LLM |
| `03_llm_stream.py` | LLM 流式对话(SSE) | LLM |
| `04_ocr.py` | 图片 OCR | OCR |
| `05_asr.py` | 音频转写 | ASR |
| `06_embeddings.py` | 文本向量 | text_embedding |
| `07_rerank.py` | RAG rerank(纯算法) | 否 |
| `08_rag_doc.py` | 文档切分 + 向量 | rag_text_embedding |
| `09_inference_video.py` | 异步视频推理 | video_embedding |
| `10_load_model.py` | 加载/查看模型 | 否 |
