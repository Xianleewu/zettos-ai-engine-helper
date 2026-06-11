# 异步任务(视频切分 / 视频推理)

部分重活支持异步:提交后引擎立即返回,真正的结果通过 `callback_url` 推回。

```python
from zettos_ai import ZettosAIClient
client = ZettosAIClient()

# 同步切分(直接返回)
segments = client.tasks.split_video("/dev/path/a.mp4", chunk_duration=10)  # [[start,end],...]

# 异步视频推理(提交即返回,结果走回调)
client.tasks.inference_video(
    "<VIDEO_ID>", async_tx_id="tx-1",
    source_path="/dev/path/a.mp4", chunk=(0, 10),
    callback_url="http://<YOUR_APP>/callback",
)
```

## ⚠️ 关于轮询(重要)

SDK 提供了 `task_status(task_id)` / `wait_for_task(task_id)`,但**当前引擎构建不解析 URL 查询串**,
`GET /task_status?task_id=...` 恒返回 `20002 "Missing 'task_id'"`(已对真机核实)。

**因此:异步结果请用 `callback_url` 接收,不要依赖轮询。**
`cancel_task` / `task_heartbeat` 走 POST body,工作正常。

`task_status` / `wait_for_task` 作为"正确接口"保留 —— 引擎修复查询串解析后即可用。
