"""Async task + sync split/embed endpoints."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any

from ..errors import ZettosTimeoutError
from ..models import TaskStatus
from ._common import extract_vector

if TYPE_CHECKING:
    from ..client import ZettosAIClient


class TasksAPI:
    def __init__(self, client: ZettosAIClient) -> None:
        self._c = client

    # -- sync --------------------------------------------------------------
    def split_video(
        self,
        source_path: str,
        chunk_duration: float | None = None,
        min_duration: float | None = None,
    ) -> list[list[float]]:
        """Sync: returns [[start, end], ...]."""
        body: dict[str, Any] = {"source_path": source_path}
        if chunk_duration is not None:
            body["chunk_duration"] = chunk_duration
        if min_duration is not None:
            body["min_duration"] = min_duration
        return self._c.post_json("/split_video", body)

    def split_doc(self, source_path: str, max_chunk_chars: int | None = None) -> list[str]:
        """Sync: returns ["chunk1", "chunk2", ...]."""
        body: dict[str, Any] = {"source_path": source_path}
        if max_chunk_chars is not None:
            body["max_chunk_chars"] = max_chunk_chars
        return self._c.post_json("/split_doc", body)

    def inference_doc(
        self,
        instance_id: str,
        text: str,
        trace_id: str | None = None,
        client_tag: str | None = None,
    ) -> list[float]:
        """Sync text embedding -> list[float]."""
        body: dict[str, Any] = {"instance_id": instance_id, "text": text}
        if trace_id is not None:
            body["trace_id"] = trace_id
        if client_tag is not None:
            body["client_tag"] = client_tag
        return extract_vector(self._c.post_json("/inference_doc", body))

    # -- async submit ------------------------------------------------------
    def split_video_async(
        self, source_path: str, async_tx_id: str, callback_url: str | None = None
    ) -> None:
        body: dict[str, Any] = {"source_path": source_path, "async_tx_id": async_tx_id}
        if callback_url is not None:
            body["callback_url"] = callback_url
        self._c.post_json("/split_video", body)

    def inference_video(
        self,
        instance_id: str,
        async_tx_id: str,
        source_path: str,
        chunk: tuple[int, int],
        callback_url: str | None = None,
    ) -> None:
        kwargs: dict[str, Any] = {"source_path": source_path, "chunk": list(chunk)}
        if callback_url is not None:
            kwargs["callback_url"] = callback_url
        self._c.post_json(
            "/inference_video",
            {"instance_id": instance_id, "async_tx_id": async_tx_id, "kwargs": kwargs},
        )

    # -- poll --------------------------------------------------------------
    def task_status(self, task_id: str) -> TaskStatus:
        """GET /task_status?task_id=... -> TaskStatus.

        Engine caveat (verified on a real device): the current engine build
        does not accept the query-string param, so this returns code 20002
        "Missing 'task_id'" regardless of the param. Prefer delivering async
        results via callback_url instead of polling. This method is kept as the
        correct interface for when the engine honors the query param.
        """
        data = self._c.get("/task_status", params={"task_id": task_id})
        return TaskStatus.from_dict(data)

    def cancel_task(self, task_id: str) -> str:
        data = self._c.post_json("/cancel_task", {"task_id": task_id})
        return data.get("status")

    def task_heartbeat(self, task_id: str) -> str:
        data = self._c.post_json("/task_heartbeat", {"task_id": task_id})
        return data.get("status")

    def wait_for_task(
        self, task_id: str, poll_interval: float = 1.0, timeout: float = 300.0
    ) -> TaskStatus:
        """Poll until the task reaches a terminal state or timeout elapses.

        Depends on task_status(); see its caveat about the engine not parsing
        query params in the current build (callback_url is the reliable path).
        """
        deadline = time.monotonic() + timeout
        while True:
            status = self.task_status(task_id)
            if status.is_terminal():
                return status
            if time.monotonic() > deadline:
                raise ZettosTimeoutError(
                    "task %s did not finish within %ss" % (task_id, timeout)
                )
            if poll_interval:
                time.sleep(poll_interval)
