# 排错

## 连不上引擎

- `ZettosConnectionError` / curl `Connection refused`:
  - 引擎默认只听 `127.0.0.1`。从别的机器访问要先开局域网监听,见 [`lan-access.md`](lan-access.md)。
  - 确认 `ZETTOS_AI_BASE_URL` 指对了 IP 和端口(默认 5000)。
  - 设备在线但端口拒绝 = 引擎没对外监听(仍绑 127.0.0.1),或服务没起。

## 调用报错(typed 异常)

| 异常 / code | 原因 | 处理 |
|-------------|------|------|
| `ModelInstanceNotFoundError` (20006) | `instance_id` 不存在或未加载 | 先 `load_model` / `status` 确认实例 |
| `ModelParamInvalidError` (20004) | kwargs 字段缺失或非法 | 对照 [`api-reference.md`](api-reference.md) 检查参数 |
| `RequestParamInvalidError` (20002) | 请求体缺失/非对象/缺字段 | 检查 instance_id、body 结构 |
| `ModelBusyError` (20003) | LLM 已有流式连接占用 | 重试或串行化请求 |
| `LLMContextExceedLimitError` (20009) | 提示超上下文长度 | 缩短输入 / 分块 |
| `TooManyRequestsError` (429) | 准入并发超限 | 按 `retry_after` 退避重试 |

## 已知引擎行为(真机实测核实)

- **`/ping` 不带信封**:返回裸 `{"status":"pong","timestamp":...}`,这是唯一例外。SDK 已正确处理。
- **`task_status` 轮询不可用**:当前引擎构建不接收 URL 查询串参数,`GET /task_status?task_id=...`
  恒返回 `20002 "Missing 'task_id'"`。**异步任务结果请用 `callback_url` 推送**,不要轮询。
  `cancel_task` / `task_heartbeat`(POST body)正常。
- **ASR 空结果**:文件无音频流 / 格式不支持 / 路径不存在时,引擎返回空 `{}` 而非报错。

## 文件路径

- `source_path` 是**设备本机**的路径(引擎在设备上读文件),不是你客户端机器的路径。
  跨机器时,要么先把文件传到设备,要么用 `base64` 参数内联传输(同步调用)。

## SDK / 安装

- `ModuleNotFoundError: zettos_ai`:在仓库根执行 `pip install -e ./sdk`。
- 跑测试:`cd sdk && python -m pytest -q`(应 67 passed)。
