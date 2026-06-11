# LLM(对话 / 摘要 / 函数调用 / 流式)

## 同步对话

```python
from zettos_ai import ZettosAIClient
client = ZettosAIClient()

reply = client.llm.chat("<LLM_ID>", "用一句话解释 RAG", max_tokens=256)
summary = client.llm.summary("<LLM_ID>", "<一段长文本>")        # 自动分块摘要
raw = client.llm.function_call("<LLM_ID>", "<提示>")            # 返回原始字符串/None
```

底层走 `POST /inference`,`kwargs = {"prompt": <str>, "method": "chat|summary|function_call|search_function"}`。
`chat`/`summary` 空输出返回 `""`;`function_call`/`search_function` 透传原始结果(可能为 `None`)。

## 流式对话(SSE)

流式接口的 prompt 是**消息数组** `list[dict]`,与同步不同:

```python
messages = [{"role": "user", "content": "讲个冷笑话"}]
for token in client.llm.chat_stream("<LLM_ID>", messages, temperature=0.7):
    print(token, end="", flush=True)
```

事件序列 `ready → data:{"v":"<token>"} → finish → close`。模型的 `<think>...</think>`
推理块由引擎自动过滤,不会下发。

## 中断

```python
client.llm.interrupt("<LLM_ID>")   # 仅对 LLM 实例有效
```

## 注意

- 同一 LLM 实例同一时刻只允许一个流式连接,并发会得到 `ModelBusyError`(20003)。
- 提示超长 → `LLMContextExceedLimitError`(20009)。
- 对应 curl:`examples/curl/chat.sh`、`examples/curl/chat_stream.sh`。
