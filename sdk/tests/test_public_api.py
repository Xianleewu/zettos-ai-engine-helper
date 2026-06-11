import json

import responses

import zettos_ai
from zettos_ai import ZettosAIClient, ZettosAIError

BASE = "http://127.0.0.1:5000"
PREFIX = BASE + "/zettos/aisdk"


def _ok(data):
    return {"code": 20000, "data": data, "message": "success"}


def test_top_level_exports():
    assert zettos_ai.ZettosAIClient is ZettosAIClient
    assert issubclass(zettos_ai.ModelInstanceNotFoundError, ZettosAIError)


@responses.activate
def test_client_ping_convenience():
    # /ping is bare (no envelope); see test_management.test_ping_uses_get.
    responses.add(responses.GET, PREFIX + "/ping", json={"status": "pong"}, status=200)
    assert ZettosAIClient(base_url=BASE).ping()["status"] == "pong"


@responses.activate
def test_client_status_convenience():
    responses.add(responses.GET, PREFIX + "/status", json=_ok([]), status=200)
    assert ZettosAIClient(base_url=BASE).status() == []


@responses.activate
def test_client_generic_inference():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok({"results": []}), status=200)
    out = ZettosAIClient(base_url=BASE).inference("face_1", source_path="<IMG>/f.jpg", return_embedding=True)
    assert out == {"results": []}
    body = json.loads(responses.calls[0].request.body)
    assert body == {
        "instance_id": "face_1",
        "kwargs": {"source_path": "<IMG>/f.jpg", "return_embedding": True},
    }
