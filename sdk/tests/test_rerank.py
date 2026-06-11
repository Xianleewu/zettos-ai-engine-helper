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
def test_rerank_builds_body_and_returns_prompt():
    responses.add(
        responses.POST,
        PREFIX + "/rerank",
        json=_ok({"prompt": "P", "files": [{"file_id": 1, "text": "t"}]}),
        status=200,
    )
    out = ZettosAIClient(base_url=BASE).reranker.rerank(
        "q",
        vec_list=[{"text": "a", "score": 0.9}],
        bm25_list=[{"text": "b", "distance": 0.2}],
        model_type=3,
    )
    assert out["prompt"] == "P"
    body = json.loads(responses.calls[0].request.body)
    assert body == {
        "query": "q",
        "vec_list": [{"text": "a", "score": 0.9}],
        "bm25_list": [{"text": "b", "distance": 0.2}],
        "model_type": 3,
    }


@responses.activate
def test_rerank_defaults_empty_lists_and_model_type_1():
    responses.add(responses.POST, PREFIX + "/rerank", json=_ok({"prompt": "", "files": []}), status=200)
    ZettosAIClient(base_url=BASE).reranker.rerank("q")
    body = json.loads(responses.calls[0].request.body)
    assert body == {"query": "q", "vec_list": [], "bm25_list": [], "model_type": 1}


@responses.activate
def test_rerank_missing_query_raises():
    responses.add(
        responses.POST,
        PREFIX + "/rerank",
        json={"code": 20004, "data": None, "message": "query is required"},
        status=200,
    )
    with pytest.raises(ModelParamInvalidError):
        ZettosAIClient(base_url=BASE).reranker.rerank("")
