import json

import responses

from zettos_ai.client import ZettosAIClient

BASE = "http://127.0.0.1:5000"
PREFIX = BASE + "/zettos/aisdk"


def _ok(data):
    return {"code": 20000, "data": data, "message": "success"}


@responses.activate
def test_ocr_recognize_with_path():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok({"text": "ABC"}), status=200)
    out = ZettosAIClient(base_url=BASE).ocr.recognize("ocr_1", source_path="<IMG>/a.png")
    assert out == {"text": "ABC"}
    body = json.loads(responses.calls[0].request.body)
    assert body == {"instance_id": "ocr_1", "kwargs": {"source_path": "<IMG>/a.png"}}


@responses.activate
def test_asr_transcribe_sets_word_timestamp():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok({"text": "hi", "segments": []}), status=200)
    out = ZettosAIClient(base_url=BASE).asr.transcribe("asr_1", source_path="<AUD>/a.wav")
    assert out["text"] == "hi"
    kw = json.loads(responses.calls[0].request.body)["kwargs"]
    assert kw == {"source_path": "<AUD>/a.wav", "word_timestamp": True}


@responses.activate
def test_asr_skip_returns_empty_dict():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok({}), status=200)
    out = ZettosAIClient(base_url=BASE).asr.transcribe("asr_1", source_path="<AUD>/silent.mp4")
    assert out == {}
