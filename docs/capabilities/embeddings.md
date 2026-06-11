# 向量(文本 / 图片 / 视频 / 多模态)

所有向量方法返回 `list[float]`(`caption` 例外,返回原始 dict)。

```python
from zettos_ai import ZettosAIClient
client = ZettosAIClient()

v_text  = client.embeddings.text("<TEXT_EMB_ID>", "一段文本")
v_image = client.embeddings.image("<IMG_EMB_ID>", source_path="/dev/path/a.jpg")
v_video = client.embeddings.video("<VID_EMB_ID>", "/dev/path/a.mp4", chunk=(0, 5), num_frames=6)
v_rag   = client.embeddings.rag_text("<RAG_EMB_ID>", text="文档内容")
caption = client.embeddings.caption("<CAP_EMB_ID>", source_path="/dev/path/a.jpg")  # dict
```

底层走 `POST /inference`,成功 data 形如 `{"vector": [...]}`,SDK 自动取出向量数组。

- 文本类用 `text`;文件类(图片/视频)用 `source_path`(设备路径)或 `base64`。
- `video` 的 `chunk=(start_sec, end_sec)` 可选,`num_frames` 控制抽帧数。
- 跨模态检索:文本向量与图片/视频向量在同一空间(取决于所配模型)。
- 示例:`examples/06_embeddings.py`。
