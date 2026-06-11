---
name: local-ocr
description: Extract text from an image using the on-device OCR model via the zettos-ai engine (private/offline). Use when the user wants to OCR a picture/scan/screenshot on their Zettlab device, read text from an image locally, or test the engine's OCR. Triggers on "OCR", "extract text from image", "read this image", "图片识别文字", "本地 OCR", "图片转文字".
---

# local-ocr

用设备上的本地 OCR 模型把图片转成文字(数据不出设备)。

## 前提
- `pip install -e <helper-repo>/sdk` 且 `ZETTOS_AI_BASE_URL` 指向引擎。
- 设备上已加载 OCR 实例(用 `local-engine-admin` 查/加载)。
- 图片要在**设备本机**的路径上(引擎在设备上读文件)。

## 用法

```bash
python run.py <OCR_INSTANCE_ID> </path/on/device/image.png>
```
