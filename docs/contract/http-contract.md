# Zettos AI Engine — 公开 HTTP 契约(权威参考)

> 本文件是 SDK / 示例 / skills / MCP 的**唯一真相来源**:引擎对外的 HTTP 契约,
> 已对真机核实(2026-06-08)。只描述对外接口,不涉及引擎内部实现。
> 路由前缀 `/zettos/aisdk`,默认端口 `5000`,默认 `bind 127.0.0.1`。

## 全局响应信封

所有 `/zettos/aisdk/*` 端点**都返回 HTTP 200**,响应体统一为:

```json
{ "code": 20000, "data": <object|array|string|null>, "message": "success" }
```

- `code` 成功为 `20000`;非 `20000` 即错误,`data` 一般为 `null`。
- 并发超限:HTTP **429**,体 `{"code":429,"data":null,"message":"too many concurrent requests (...)"}`,响应头 `Retry-After: 1`。
- 节点 drain 中:HTTP **503**,体 `{"schema":"zynn.node.control.v1","error":"node draining"}`(非信封结构)。

### 错误码表

| code  | 含义 |
|-------|------|
| 20000 | success |
| 20001 | failed(通用失败 / OOM) |
| 20002 | request param invalid(请求体缺失/非对象/缺字段) |
| 20003 | model busy |
| 20004 | model param invalid(kwargs 字段非法) |
| 20005 | model load failed |
| 20006 | model instance not found |
| 20007 | model release failed |
| 20008 | model file not found |
| 20009 | model llm context exceed limit |
| 20010 | failed to malloc npu memory |
| 20011 | file not found |
| 20012 | model instance id is wrong |

### 请求体校验(Python 语义)

- falsy 体(`null` / `false` / `0` / `""` / `[]` / `{}`)→ 拒绝。
- 期望对象但收到非对象(list/str/number/bool)→ `code 20001`,message `"'<type>' object has no attribute 'get'"`。

## 模型类型(`model_type`)

`llm` · `asr` · `ocr` · `text_embedding` · `image_embedding` · `video_embedding` ·
`caption_embedding` · `rag_text_embedding` · `face`。
**能力由已加载模型的 `output_format` 决定,不是请求参数**;请求只用 `instance_id` 选模型。

---

## 健康 / 状态 / 管理

### GET|POST `/ping`
请求:无。**注意:`/ping` 是唯一不走信封的端点** —— 直接返回裸对象
`{"status":"pong","timestamp":<float>}`(已对真机核实)。
仅 OOM 兜底才返回信封 `{"code":20001,...}`。SDK 用 `get_raw` 处理它。

### GET|POST `/status`
请求(可选):`{"instance_id": "<id>"}`。
- 带 `instance_id`:`data = {"instance_id","model_type","status"}`(`status`:0=空闲,1=忙)。找不到 → `20006`。
- 不带:`data = [ {instance_id,model_type,status}, ... ]`。

### GET|POST `/list_model_configs`
请求:无。响应:`data = [ {"model_type","memory_usage"(MiB)}, ... ]`。

### GET|POST `/engine_snapshot`
请求:无。响应:`data` 为大型嵌套快照(schema_version / models[] / resources{} / 各 pipeline DAG 遥测)。SDK 原样返回 dict。

### POST `/reset`
请求:无。卸载所有模型,**总是** `20000`,`data=null`。

### POST `/load_model`
请求(**JSON 数组**):
```json
[ { "model_type":"<必填>", "model_path":"<可选>", "det_model_path":"<可选,OCR>",
    "backend":"<可选>", "device":"<可选>", "core":<可选 int,默认 -1>, "version":"<可选>" } ]
```
响应:`data = [ {"model_type","instance_id"}, ... ]`。
语义:任一项失败即中止并**回滚**已加载项,无部分成功。空数组 → `20002`;未知 `model_type` → `20004`;加载失败 → `20005`。

### POST `/reload_model`
请求:`{"instance_id":"<必填>", 以下三选一: "pipeline_string" | "pipeline_config_path" | "pipeline"(对象),
可选 meta: model_path/backend/device/version/input_format/output_format, "drain_timeout_ms":<int>}`。
响应:`data = {instance_id, old_dag_name, old_dag_version, old_dag_hash, new_dag_name, new_dag_version, new_dag_hash}`。

### POST `/release_model`
请求(**JSON 数组**):`[ {"instance_id":"<id>"} ]`。
响应:`data=null`。缺失/忙的实例静默跳过,**总是** `20000`。

### POST `/resize_model_pool`
请求:`{"instance_id","stage_id","max_instances":<1..1024>}`。响应:回显三字段。越界/缺字段 → `20002`。

### POST `/resize_stage_workers`
请求:`{"instance_id","stage_id","active_workers":<1..1024>}`。响应:回显三字段。越界/缺字段 → `20002`。

---

## 同步推理 `/inference`

POST `/inference`。顶层字段:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `instance_id` | string | 是 | 已加载实例,缺失/未加载 → `20006` |
| `kwargs` | object | 否 | 能力相关参数(见下) |
| `async_tx_id` | string\|number | 否 | 非空/非零 → 异步模式,立即返回 `data=null` |
| `request_context` | object | 否 | `client_tag`/`trace_id`/`deadline_ns`/`timeout_ms`(0..86400000) |

按能力(由模型 `output_format` 决定)的 `kwargs` 与 `data`:

| 能力 | 必填 kwargs | 可选 kwargs | 成功 `data` |
|------|-------------|-------------|-------------|
| LLM | `prompt`(string), `method`("chat"/"summary"/"function_call"/"search_function") | `max_tokens` | chat/summary → string;function_call/search_function → string 或 null;空输出 chat/summary → `""` |
| ASR | `source_path` | `word_timestamp`(默认真), `base64` | `{text, segments:[...]}`;无音频/不支持 → `{}` |
| OCR | `source_path` | `base64` | `{text, lines:[...]}`(pipeline 相关) |
| text_embedding | `text` | — | `{"vector":[...]}` |
| image_embedding | `source_path` | `base64` | `{"vector":[...]}` |
| video_embedding | `source_path` | `chunk`([start,end]), `num_frames`, `base64` | `{"vector":[...]}` |
| rag_text_embedding | `text` 或 `source_path` | — | `{"vector":[...]}` |
| caption_embedding | `source_path` | `base64` | `{caption, embedding, ...}` |
| face | `source_path` | `rec_instance_id`,`return_embedding`(默认真),`detect_pet`(默认真),`pet_det_instance_id`,`pet_rec_instance_id`,`base64` | `{"results":[{face_id,embedding,bbox,...}]}` |

错误优先级:缺体→`20002`;缺 `instance_id`→`20002`;未加载→`20006`;LLM 并发→`20003`;base64 解码失败→`20002`;kwargs 非法→`20004`。
`base64` 仅同步路径生效(无 `source_path` 时解码到 memfd)。

---

## 流式 `/chat_stream`(SSE)

POST `/chat_stream`,`Content-Type: application/json`。请求:
```json
{ "instance_id":"<id>",
  "kwargs": { "prompt":[{"role":"user","content":"..."}],
              "max_tokens":0, "temperature":0.7, "top_p":0.8, "top_k":20 } }
```
- `kwargs.prompt` **必须是 `list[dict[str,str]]`**;字符串单轮会被拒(`20004` "prompt must be a list[dict[str, str]]")。
- 非 LLM 实例 → `20004`;忙 → `20003`;超上下文 → `20009`。

响应 `Content-Type: text/event-stream`,事件序列:
```
event: ready

data: {"v":"Hello"}

data: {"v":" world"}

event: finish

event: close

```
- token 事件无 `event:` 名,体为 `{"v":"<token>"}`(JSON 转义)。
- 终止 = `finish` + `close`。
- 背压(可选):`event: backpressure` + `data:{"status":5001,"status_name":"BACKPRESSURE","retry_after_ms":100}`。
- `<think>...</think>` 块被引擎自动过滤,不下发。

### POST `/interrupt`
请求:`{"instance_id":"<id>"}`(仅 LLM)。响应:`data=null`。缺 id → `20002`;未加载 → `20006`;非 LLM → `20004`。

---

## rerank `/rerank`

POST `/rerank`(纯算法,无模型推理)。请求:
```json
{ "query":"<必填非空>",
  "vec_list":[ {"text":"...","score":0,"cos_sim":0,"file_id":null} ],
  "bm25_list":[ {"text":"...","distance":0,"file_id":null} ],
  "model_type": 1 }
```
响应:`data = {"prompt":"<拼好的模板>", "files":[ {"file_id","text"} ]}`(top 3)。
缺 `query` → `20004`("query is required");`vec_list`/`bm25_list` 非数组或元素非对象 → `20001`。

---

## 异步任务

### POST `/split_video`
同步(无 `async_tx_id`/`callback_url`):`{"source_path","chunk_duration"?,"min_duration"?}` → `data=[[start,end],...]`。
异步(有 `callback_url`/`async_tx_id`):立即 `data=null`,结果走回调。文件不存在(同步)→ `20011`。

### POST `/split_doc`
同步:`{"source_path","max_chunk_chars"?}` → `data=["chunk1","chunk2",...]`。
异步:`{"async_tx_id","kwargs":{"source_path","max_chunk_chars"?}}` → `data=null`。

### POST `/inference_video`(异步)
`{"instance_id","async_tx_id","kwargs":{"source_path","chunk":[int,int],"callback_url"?}}` → `data=null`。
`chunk` 必须是 `[int,int]`;文件不存在 → `20011`;实例未加载 → `20006`。

### POST `/inference_doc`(同步文本向量)
`{"instance_id","text"(非空),"trace_id"?,"client_tag"?}` → `data={"vector":[...]}`。
空 `text` → `20004`("text must be a string and not empty");类型不符 → `20002`("wrong model type")。

### GET `/task_status?task_id=<id>`
`data = {"task_id","status","progress"(-1 时省略),"error"(空时省略)}`。
`status`:`pending`/`running`/`completed`/`failed`/`cancelled`。缺 `task_id` → `20002`;查不到 → `20001`("Task not found")。

> ⚠️ **真机实测限制**:当前引擎构建**不接收 URL 查询串参数**,所以
> `GET /task_status?task_id=...` 永远返回 `20002 "Missing 'task_id'"` —— 即按文档形式
> 调用也拿不到任务状态。**结论:异步任务结果应走
> `callback_url` 推送,不要依赖 `task_status` 轮询。** `cancel_task`/`task_heartbeat` 走 POST
> body,正常工作。SDK 的 `tasks.task_status()`/`wait_for_task()` 保留为"正确接口"(引擎修复后即可用),
> 但其 docstring 已标注此限制。

### POST `/cancel_task`
`{"task_id"}` → `data={"status": "cancelled"|"running"|"completed"|"failed"|"unknown"}`。仅能取消 `pending`。

### POST `/task_heartbeat`
`{"task_id"}` → `data={"status": <同上枚举>}`。

---

## 异步生命周期

1. 提交异步端点 → 同步校验参数 → 创建后台任务 → 立即 `data=null`。
2. 轮询 `/task_status?task_id=` → `pending→running→completed/failed/cancelled`。
3. 完成后若带 `callback_url`,引擎 POST 结果到该 URL。
4. `/cancel_task` 只对 `pending` 生效。
