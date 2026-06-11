# curl 对照

与 `examples/*.py` 等价的裸 HTTP 调用,给不写 Python 的用户参考。

所有脚本读环境变量 `BASE`(默认 `http://127.0.0.1:5000`):

```bash
export BASE=http://<DEVICE_IP>:5000
bash ping_status.sh
bash rerank.sh                       # 纯算法,无需模型
bash chat.sh <LLM_INSTANCE_ID> "你好"
```

响应信封统一为 `{"code":20000,"data":...,"message":"success"}`,**唯一例外是 `/ping`**
(裸返回 `{"status":"pong","timestamp":...}`,不带信封)。
