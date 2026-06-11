# API 参考

引擎对外的 HTTP API。路由前缀 `/zettos/aisdk`,默认端口 `5000`。

- **精确字段/错误码/SSE 格式**:见权威契约 [`contract/http-contract.md`](contract/http-contract.md)。
- 本页是**实用速查**:每个端点给出 SDK 调用 + curl + 关键字段。

## 响应信封

除 `/ping` 外,所有端点返回:

```json
{ "code": 20000, "data": <载荷|null>, "message": "success" }
```

`code == 20000` 为成功;其余为错误(`data` 通常为 `null`)。HTTP 状态恒为 200
(并发超限 429、drain 503 除外)。SDK 自动拆信封并把非 0 码映射为 typed 异常。

### 错误码 → SDK 异常

| code | 异常 | 含义 |
|------|------|------|
| 20001 | `AISDKFailedError` | 通用失败 |
| 20002 | `RequestParamInvalidError` | 请求体缺失/非对象/缺字段 |
| 20003 | `ModelBusyError` | 模型忙 |
| 20004 | `ModelParamInvalidError` | kwargs 字段非法 |
| 20005 | `ModelLoadFailedError` | 模型加载失败 |
| 20006 | `ModelInstanceNotFoundError` | 实例不存在/未加载 |
| 20009 | `LLMContextExceedLimitError` | 超上下文长度 |
| 20011 | `EngineFileNotFoundError` | 输入文件不存在 |
| — | `TooManyRequestsError` (429) / `NodeDrainingError` (503) | 准入/排空 |

---

## 健康 / 状态

| 端点 | 方法 | SDK | 说明 |
|------|------|-----|------|
| `/ping` | GET | `client.ping()` | **裸响应** `{"status":"pong","timestamp":<float>}`(无信封) |
| `/status` | GET / POST | `client.status()` / `client.status(id)` | 无参 GET 返回全部;带 `instance_id` POST 返回单个 |
| `/list_model_configs` | GET | `client.management.list_model_configs()` | 可配置模型类型 + 显存估算 |
| `/engine_snapshot` | GET | `client.management.engine_snapshot()` | 大型遥测快照 |

```bash
curl -s http://<DEVICE_IP>:5000/zettos/aisdk/ping
curl -s http://<DEVICE_IP>:5000/zettos/aisdk/status
```

## 模型管理

| 端点 | 方法 | SDK |
|------|------|-----|
| `/load_model` | POST(数组体) | `client.management.load_model([{...}])` |
| `/reload_model` | POST | `client.management.reload_model(id, ...)` |
| `/release_model` | POST(数组体) | `client.management.release_model([ids])` |
| `/reset` | POST(无体) | `client.management.reset()` |
| `/resize_model_pool` | POST | `client.management.resize_model_pool(id, stage, n)` |
| `/resize_stage_workers` | POST | `client.management.resize_stage_workers(id, stage, n)` |

`load_model` 请求是 **JSON 数组**,任一项失败即整体回滚:

```bash
curl -s -X POST http://<DEVICE_IP>:5000/zettos/aisdk/load_model \
  -H 'Content-Type: application/json' \
  -d '[{"model_type":"ocr","model_path":"<MODEL_DIR>/ocr"}]'
```

## 同步推理 `/inference`

POST，靠 `instance_id` 选模型,能力由模型 `output_format` 决定。`kwargs` 随能力变化:

| 能力 | SDK | 关键 kwargs | 成功 data |
|------|-----|-------------|-----------|
| LLM | `client.llm.chat/summary/function_call(id, prompt)` | `prompt`(str)+`method` | 字符串 |
| OCR | `client.ocr.recognize(id, source_path=...)` | `source_path` | `{text, lines}` |
| ASR | `client.asr.transcribe(id, source_path=...)` | `source_path`,`word_timestamp` | `{text, segments}` 或 `{}` |
| 文本向量 | `client.embeddings.text(id, text)` | `text` | `{vector:[...]}` |
| 图片向量 | `client.embeddings.image(id, source_path=...)` | `source_path` | `{vector:[...]}` |
| 视频向量 | `client.embeddings.video(id, path, chunk, num_frames)` | `source_path`,`chunk`,`num_frames` | `{vector:[...]}` |
| 人脸 | `client.inference(id, source_path=...)` | `source_path`,`return_embedding`… | `{results:[...]}` |

```bash
curl -s -X POST http://<DEVICE_IP>:5000/zettos/aisdk/inference \
  -H 'Content-Type: application/json' \
  -d '{"instance_id":"<LLM_ID>","kwargs":{"prompt":"你好","method":"chat"}}'
```

## 流式 `/chat_stream`(SSE)

POST。`kwargs.prompt` **必须是消息数组** `list[dict]`。事件序列
`ready → data:{"v":"<token>"} → finish → close`,`<think>` 块自动过滤。

```python
for token in client.llm.chat_stream("<LLM_ID>", [{"role": "user", "content": "你好"}]):
    print(token, end="", flush=True)
```

`POST /interrupt {"instance_id":...}` → `client.llm.interrupt(id)` 中断当前生成。

## rerank `/rerank`(纯算法)

POST,无需模型。RRF 融合向量召回 + BM25 召回,返回拼好的 prompt。

```python
client.reranker.rerank(query, vec_list=[...], bm25_list=[...], model_type=1)
# -> {"prompt": "...", "files": [{"file_id", "text"}]}
```

## 异步任务

| 端点 | 方法 | SDK | 同/异步 |
|------|------|-----|---------|
| `/split_video` | POST | `client.tasks.split_video(path)` / `split_video_async(...)` | 同步返回分段 / 异步 |
| `/split_doc` | POST | `client.tasks.split_doc(path)` | 同步返回文本块 |
| `/inference_video` | POST | `client.tasks.inference_video(id, tx, path, chunk, callback_url)` | 异步 |
| `/inference_doc` | POST | `client.tasks.inference_doc(id, text)` | 同步,返回向量 |
| `/cancel_task` | POST | `client.tasks.cancel_task(task_id)` | 读 body,正常 |
| `/task_heartbeat` | POST | `client.tasks.task_heartbeat(task_id)` | 读 body,正常 |
| `/task_status` | GET | `client.tasks.task_status(task_id)` | ⚠️ 见下 |

> ⚠️ **真机实测**:当前引擎构建不解析 URL 查询串,`GET /task_status?task_id=...` 恒返回
> `20002 "Missing 'task_id'"`。**异步结果请用 `callback_url` 推送,不要依赖轮询。**

## metrics / node(运维)

`GET /metrics`(Prometheus 文本)、`GET /node/health`、`/node/capacity` 等运维端点不走 AISDK 信封,
SDK 未封装,直接 curl 即可。
