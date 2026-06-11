import json

import pytest
import responses

from zettos_ai.client import ZettosAIClient
from zettos_ai.errors import ZettosTimeoutError
from zettos_ai.models import TaskStatus

BASE = "http://127.0.0.1:5000"
PREFIX = BASE + "/zettos/aisdk"


def _ok(data):
    return {"code": 20000, "data": data, "message": "success"}


@responses.activate
def test_split_video_sync_returns_chunks():
    responses.add(responses.POST, PREFIX + "/split_video", json=_ok([[0, 5], [5, 10]]), status=200)
    out = ZettosAIClient(base_url=BASE).tasks.split_video("<VID>/a.mp4", chunk_duration=5)
    assert out == [[0, 5], [5, 10]]
    assert json.loads(responses.calls[0].request.body) == {
        "source_path": "<VID>/a.mp4",
        "chunk_duration": 5,
    }


@responses.activate
def test_split_doc_sync_returns_chunks():
    responses.add(responses.POST, PREFIX + "/split_doc", json=_ok(["c1", "c2"]), status=200)
    out = ZettosAIClient(base_url=BASE).tasks.split_doc("<DOC>/a.txt")
    assert out == ["c1", "c2"]


@responses.activate
def test_inference_doc_returns_vector():
    responses.add(responses.POST, PREFIX + "/inference_doc", json=_ok({"vector": [0.5]}), status=200)
    out = ZettosAIClient(base_url=BASE).tasks.inference_doc("rag_1", "text")
    assert out == [0.5]
    assert json.loads(responses.calls[0].request.body) == {
        "instance_id": "rag_1",
        "text": "text",
    }


@responses.activate
def test_inference_video_async_posts_kwargs():
    responses.add(responses.POST, PREFIX + "/inference_video", json=_ok(None), status=200)
    ZettosAIClient(base_url=BASE).tasks.inference_video(
        "vid_1", "tx-1", "<VID>/a.mp4", chunk=(0, 5)
    )
    body = json.loads(responses.calls[0].request.body)
    assert body == {
        "instance_id": "vid_1",
        "async_tx_id": "tx-1",
        "kwargs": {"source_path": "<VID>/a.mp4", "chunk": [0, 5]},
    }


@responses.activate
def test_task_status_returns_dataclass():
    responses.add(
        responses.GET,
        PREFIX + "/task_status",
        json=_ok({"task_id": "t1", "status": "running", "progress": 0.4}),
        status=200,
    )
    st = ZettosAIClient(base_url=BASE).tasks.task_status("t1")
    assert st == TaskStatus("t1", "running", 0.4, "")


@responses.activate
def test_cancel_task_returns_status_string():
    responses.add(responses.POST, PREFIX + "/cancel_task", json=_ok({"status": "cancelled"}), status=200)
    assert ZettosAIClient(base_url=BASE).tasks.cancel_task("t1") == "cancelled"


@responses.activate
def test_wait_for_task_polls_until_terminal():
    responses.add(responses.GET, PREFIX + "/task_status", json=_ok({"task_id": "t1", "status": "running"}), status=200)
    responses.add(responses.GET, PREFIX + "/task_status", json=_ok({"task_id": "t1", "status": "completed"}), status=200)
    st = ZettosAIClient(base_url=BASE).tasks.wait_for_task("t1", poll_interval=0)
    assert st.status == "completed"


@responses.activate
def test_wait_for_task_times_out():
    responses.add(responses.GET, PREFIX + "/task_status", json=_ok({"task_id": "t1", "status": "running"}), status=200)
    with pytest.raises(ZettosTimeoutError):
        ZettosAIClient(base_url=BASE).tasks.wait_for_task("t1", poll_interval=0, timeout=-1)
