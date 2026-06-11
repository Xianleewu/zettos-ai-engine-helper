import json

import responses

from zettos_ai.client import ZettosAIClient

BASE = "http://127.0.0.1:5000"
PREFIX = BASE + "/zettos/aisdk"


def _ok(data):
    return {"code": 20000, "data": data, "message": "success"}


@responses.activate
def test_text_embedding_returns_vector():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok({"vector": [0.1, 0.2]}), status=200)
    out = ZettosAIClient(base_url=BASE).embeddings.text("emb_1", "hello")
    assert out == [0.1, 0.2]
    assert json.loads(responses.calls[0].request.body)["kwargs"] == {"text": "hello"}


@responses.activate
def test_image_embedding_uses_source_path():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok({"vector": [1.0]}), status=200)
    ZettosAIClient(base_url=BASE).embeddings.image("img_1", source_path="<IMG>/a.jpg")
    assert json.loads(responses.calls[0].request.body)["kwargs"] == {"source_path": "<IMG>/a.jpg"}


@responses.activate
def test_video_embedding_includes_chunk_and_frames():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok({"vector": [2.0]}), status=200)
    ZettosAIClient(base_url=BASE).embeddings.video("vid_1", "<VID>/a.mp4", chunk=(0, 5), num_frames=6)
    kw = json.loads(responses.calls[0].request.body)["kwargs"]
    assert kw == {"source_path": "<VID>/a.mp4", "chunk": [0, 5], "num_frames": 6}


@responses.activate
def test_rag_text_with_text():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok({"vector": [3.0]}), status=200)
    ZettosAIClient(base_url=BASE).embeddings.rag_text("rag_1", text="doc")
    assert json.loads(responses.calls[0].request.body)["kwargs"] == {"text": "doc"}


@responses.activate
def test_caption_returns_raw_dict():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok({"caption": "a cat"}), status=200)
    out = ZettosAIClient(base_url=BASE).embeddings.caption("cap_1", source_path="<IMG>/cat.jpg")
    assert out == {"caption": "a cat"}
