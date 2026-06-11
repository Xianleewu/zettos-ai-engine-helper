# ASR(语音转文字)

```python
from zettos_ai import ZettosAIClient
client = ZettosAIClient()

result = client.asr.transcribe(
    "<ASR_ID>",
    source_path="/path/on/device/audio.wav",
    word_timestamp=True,
)
print(result.get("text"))
print(result.get("segments"))   # 带时间戳的分段
```

- 支持音频与视频文件;视频会抽取音轨。
- **无音频流 / 格式不支持 / 文件缺失** → 引擎返回空 `{}`(不是报错),SDK 原样返回 `{}`。
- `word_timestamp` 默认 `True`。
- 示例:`examples/05_asr.py`。
