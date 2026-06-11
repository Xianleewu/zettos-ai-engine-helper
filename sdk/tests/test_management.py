import json

import responses

from zettos_ai.client import ZettosAIClient
from zettos_ai.models import ModelInfo

BASE = "http://127.0.0.1:5000"
PREFIX = BASE + "/zettos/aisdk"


def _ok(data):
    return {"code": 20000, "data": data, "message": "success"}


@responses.activate
def test_ping_uses_get():
    # /ping returns a BARE body (no AISDK envelope) — verified against the
    # real engine: {"status":"pong","timestamp":<float>}.
    responses.add(
        responses.GET,
        PREFIX + "/ping",
        json={"status": "pong", "timestamp": 1.0},
        status=200,
    )
    out = ZettosAIClient(base_url=BASE).management.ping()
    assert out["status"] == "pong"
    assert out["timestamp"] == 1.0


@responses.activate
def test_status_all_uses_get_and_returns_models():
    responses.add(
        responses.GET,
        PREFIX + "/status",
        json=_ok([{"instance_id": "llm_1", "model_type": "llm", "status": 0}]),
        status=200,
    )
    out = ZettosAIClient(base_url=BASE).management.status()
    assert out == [ModelInfo("llm_1", "llm", 0)]


@responses.activate
def test_status_one_uses_post():
    responses.add(
        responses.POST,
        PREFIX + "/status",
        json=_ok({"instance_id": "llm_1", "model_type": "llm", "status": 1}),
        status=200,
    )
    out = ZettosAIClient(base_url=BASE).management.status("llm_1")
    assert out == ModelInfo("llm_1", "llm", 1)
    assert json.loads(responses.calls[0].request.body) == {"instance_id": "llm_1"}


@responses.activate
def test_load_model_posts_array():
    responses.add(
        responses.POST,
        PREFIX + "/load_model",
        json=_ok([{"model_type": "ocr", "instance_id": "ocr_1"}]),
        status=200,
    )
    out = ZettosAIClient(base_url=BASE).management.load_model(
        [{"model_type": "ocr", "model_path": "<MODEL_DIR>/ocr"}]
    )
    assert out[0]["instance_id"] == "ocr_1"
    assert json.loads(responses.calls[0].request.body) == [
        {"model_type": "ocr", "model_path": "<MODEL_DIR>/ocr"}
    ]


@responses.activate
def test_release_model_wraps_ids():
    responses.add(responses.POST, PREFIX + "/release_model", json=_ok(None), status=200)
    ZettosAIClient(base_url=BASE).management.release_model(["a", "b"])
    assert json.loads(responses.calls[0].request.body) == [
        {"instance_id": "a"},
        {"instance_id": "b"},
    ]


@responses.activate
def test_list_model_configs():
    responses.add(
        responses.GET,
        PREFIX + "/list_model_configs",
        json=_ok([{"model_type": "llm", "memory_usage": 2048}]),
        status=200,
    )
    out = ZettosAIClient(base_url=BASE).management.list_model_configs()
    assert out[0]["model_type"] == "llm"


@responses.activate
def test_reset_posts_without_body():
    responses.add(responses.POST, PREFIX + "/reset", json=_ok(None), status=200)
    ZettosAIClient(base_url=BASE).management.reset()
    assert responses.calls[0].request.body in (None, b"", "")
