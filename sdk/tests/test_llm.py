import json

import pytest
import responses

from zettos_ai.client import ZettosAIClient
from zettos_ai.errors import ModelParamInvalidError

BASE = "http://127.0.0.1:5000"
PREFIX = BASE + "/zettos/aisdk"


def _ok(data):
    return {"code": 20000, "data": data, "message": "success"}


@responses.activate
def test_chat_sends_method_and_returns_string():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok("hi there"), status=200)
    out = ZettosAIClient(base_url=BASE).llm.chat("llm_1", "hello", max_tokens=64)
    assert out == "hi there"
    body = json.loads(responses.calls[0].request.body)
    assert body == {
        "instance_id": "llm_1",
        "kwargs": {"prompt": "hello", "method": "chat", "max_tokens": 64},
    }


@responses.activate
def test_chat_empty_output_returns_empty_string():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok(""), status=200)
    assert ZettosAIClient(base_url=BASE).llm.chat("llm_1", "x") == ""


@responses.activate
def test_summary_uses_summary_method():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok("short"), status=200)
    ZettosAIClient(base_url=BASE).llm.summary("llm_1", "long text")
    assert json.loads(responses.calls[0].request.body)["kwargs"]["method"] == "summary"


@responses.activate
def test_function_call_defaults_max_tokens_256():
    responses.add(responses.POST, PREFIX + "/inference", json=_ok('{"f":1}'), status=200)
    ZettosAIClient(base_url=BASE).llm.function_call("llm_1", "call")
    kw = json.loads(responses.calls[0].request.body)["kwargs"]
    assert kw["method"] == "function_call"
    assert kw["max_tokens"] == 256


@responses.activate
def test_bad_method_raises():
    responses.add(
        responses.POST,
        PREFIX + "/inference",
        json={"code": 20004, "data": None, "message": "Unsupported LLM method"},
        status=200,
    )
    with pytest.raises(ModelParamInvalidError):
        ZettosAIClient(base_url=BASE).llm.chat("llm_1", "x")


@responses.activate
def test_interrupt_posts_instance_id():
    responses.add(responses.POST, PREFIX + "/interrupt", json=_ok(None), status=200)
    ZettosAIClient(base_url=BASE).llm.interrupt("llm_1")
    assert json.loads(responses.calls[0].request.body) == {"instance_id": "llm_1"}


@responses.activate
def test_chat_stream_yields_tokens():
    sse = (
        "event: ready\n\n"
        'data: {"v":"Hel"}\n\n'
        'data: {"v":"lo"}\n\n'
        "event: finish\n\n"
        "event: close\n\n"
    )
    responses.add(
        responses.POST,
        PREFIX + "/chat_stream",
        body=sse,
        status=200,
        content_type="text/event-stream",
    )
    client = ZettosAIClient(base_url=BASE)
    tokens = list(
        client.llm.chat_stream("llm_1", [{"role": "user", "content": "hi"}])
    )
    assert tokens == ["Hel", "lo"]
    body = json.loads(responses.calls[0].request.body)
    assert body["kwargs"]["prompt"] == [{"role": "user", "content": "hi"}]
    assert body["kwargs"]["temperature"] == 0.7
