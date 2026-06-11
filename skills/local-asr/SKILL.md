---
name: local-asr
description: Transcribe audio or video to text using the on-device ASR model via the zettos-ai engine (private/offline). Use when the user wants to transcribe a recording/meeting/voice memo on their Zettlab device, get speech-to-text locally, or test the engine's ASR. Triggers on "transcribe", "speech to text", "ASR", "音频转文字", "语音转写", "本地转录".
---

# local-asr

用设备上的本地 ASR 模型把音频/视频转成文字(数据不出设备)。

## 前提
- `pip install -e <helper-repo>/sdk` 且 `ZETTOS_AI_BASE_URL` 指向引擎。
- 设备上已加载 ASR 实例(用 `local-engine-admin` 查/加载)。
- 音视频文件在**设备本机**路径上。无音频流/格式不支持时引擎返回空 `{}`。

## 用法

```bash
python run.py <ASR_INSTANCE_ID> </path/on/device/audio.wav>
```
