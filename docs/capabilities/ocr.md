# OCR(图片转文字)

```python
from zettos_ai import ZettosAIClient
client = ZettosAIClient()

result = client.ocr.recognize("<OCR_ID>", source_path="/path/on/device/image.png")
print(result)   # pipeline 相关,通常 {"text": ..., "lines": [...]}
```

- `source_path` 是**设备本机**的文件路径(引擎在设备上读取),不是你本地机器的路径。
- 也可传 base64(无 source_path 时):`client.ocr.recognize("<OCR_ID>", base64="<b64>")`。
- 缺 `source_path` 且无 `base64` → `ModelParamInvalidError`(20004)。
- 对应 curl:`examples/curl/ocr.sh`;示例:`examples/04_ocr.py`。
