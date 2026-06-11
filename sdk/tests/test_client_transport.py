import os

import pytest
import requests
import responses

from zettos_ai.client import ZettosAIClient
from zettos_ai.errors import (
    ModelInstanceNotFoundError,
    ModelParamInvalidError,
    TooManyRequestsError,
    NodeDrainingError,
    ZettosConnectionError,
)

BASE = "http://127.0.0.1:5000"
PREFIX = BASE + "/zettos/aisdk"


def test_base_url_precedence(monkeypatch):
    monkeypatch.setenv("ZETTOS_AI_BASE_URL", "http://203.0.113.9:6000")
    assert ZettosAIClient().base_url == "http://203.0.113.9:6000"
    assert ZettosAIClient(base_url="http://198.51.100.1:5000/").base_url == "http://198.51.100.1:5000"


def test_default_base_url(monkeypatch):
    monkeypatch.delenv("ZETTOS_AI_BASE_URL", raising=False)
    assert ZettosAIClient().base_url == "http://127.0.0.1:5000"


@responses.activate
def test_post_json_unwraps_data():
    responses.add(
        responses.POST,
        PREFIX + "/status",
        json={"code": 20000, "data": {"model_type": "llm"}, "message": "success"},
        status=200,
    )
    data = ZettosAIClient(base_url=BASE).post_json("/status", {"instance_id": "x"})
    assert data == {"model_type": "llm"}


@responses.activate
def test_error_code_raises_typed():
    responses.add(
        responses.POST,
        PREFIX + "/status",
        json={"code": 20006, "data": None, "message": "model instance not found"},
        status=200,
    )
    with pytest.raises(ModelInstanceNotFoundError) as ei:
        ZettosAIClient(base_url=BASE).post_json("/status", {"instance_id": "missing"})
    assert ei.value.code == 20006


@responses.activate
def test_get_passes_query_params():
    responses.add(
        responses.GET,
        PREFIX + "/task_status",
        json={"code": 20000, "data": {"task_id": "t1", "status": "running"}, "message": "success"},
        status=200,
    )
    data = ZettosAIClient(base_url=BASE).get("/task_status", params={"task_id": "t1"})
    assert data["task_id"] == "t1"
    assert responses.calls[0].request.url == PREFIX + "/task_status?task_id=t1"


@responses.activate
def test_429_raises_too_many_requests():
    responses.add(
        responses.POST,
        PREFIX + "/inference",
        json={"code": 429, "data": None, "message": "too many"},
        status=429,
        headers={"Retry-After": "1"},
    )
    with pytest.raises(TooManyRequestsError) as ei:
        ZettosAIClient(base_url=BASE).post_json("/inference", {"instance_id": "x"})
    assert ei.value.retry_after == 1


@responses.activate
def test_503_raises_node_draining():
    responses.add(
        responses.GET,
        PREFIX + "/status",
        json={"schema": "zynn.node.control.v1", "error": "node draining"},
        status=503,
    )
    with pytest.raises(NodeDrainingError):
        ZettosAIClient(base_url=BASE).get("/status")


@responses.activate
def test_connection_error_wrapped():
    responses.add(
        responses.POST,
        PREFIX + "/ping",
        body=requests.exceptions.ConnectionError("refused"),
    )
    with pytest.raises(ZettosConnectionError):
        ZettosAIClient(base_url=BASE).post_json("/ping", {"a": 1})


@responses.activate
def test_inference_helper_builds_body():
    responses.add(
        responses.POST,
        PREFIX + "/inference",
        json={"code": 20000, "data": {"vector": [0.1, 0.2]}, "message": "success"},
        status=200,
    )
    data = ZettosAIClient(base_url=BASE)._inference("emb_1", {"text": "hi"})
    assert data == {"vector": [0.1, 0.2]}
    sent = responses.calls[0].request.body
    import json as _json

    assert _json.loads(sent) == {"instance_id": "emb_1", "kwargs": {"text": "hi"}}


@responses.activate
def test_post_sse_returns_streaming_response():
    responses.add(
        responses.POST,
        PREFIX + "/chat_stream",
        body="event: ready\n\n",
        status=200,
        content_type="text/event-stream",
    )
    resp = ZettosAIClient(base_url=BASE).post_sse("/chat_stream", {"instance_id": "llm_1"})
    assert resp.status_code == 200


@responses.activate
def test_post_sse_raises_on_json_error_before_upgrade():
    responses.add(
        responses.POST,
        PREFIX + "/chat_stream",
        json={"code": 20004, "data": None, "message": "prompt must be a list[dict[str, str]]"},
        status=200,
        content_type="application/json",
    )
    with pytest.raises(ModelParamInvalidError):
        ZettosAIClient(base_url=BASE).post_sse("/chat_stream", {"instance_id": "llm_1"})


@responses.activate
def test_post_sse_429_raises_with_retry_after():
    responses.add(
        responses.POST,
        PREFIX + "/chat_stream",
        json={"code": 429, "data": None, "message": "too many"},
        status=429,
        headers={"Retry-After": "2"},
    )
    with pytest.raises(TooManyRequestsError) as ei:
        ZettosAIClient(base_url=BASE).post_sse("/chat_stream", {"instance_id": "llm_1"})
    assert ei.value.retry_after == 2
