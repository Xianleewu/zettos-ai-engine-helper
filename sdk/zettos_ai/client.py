"""ZettosAIClient — transport, envelope unwrapping, error mapping.

Capability namespaces are attached in __init__ in later tasks. This file's
transport methods (post_json/get/post_sse/_inference) are the only place that
touches HTTP and the AISDK envelope.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING, Any

import requests

from .errors import (
    NodeDrainingError,
    TooManyRequestsError,
    ZettosConnectionError,
    ZettosTimeoutError,
    code_to_exception,
)

if TYPE_CHECKING:
    from .models import ModelInfo

DEFAULT_BASE_URL = "http://127.0.0.1:5000"
ROUTE_PREFIX = "/zettos/aisdk"
SUCCESS_CODE = 20000


class ZettosAIClient:
    def __init__(
        self,
        base_url: str | None = None,
        timeout: float = 30.0,
        session: requests.Session | None = None,
    ) -> None:
        resolved = base_url or os.environ.get("ZETTOS_AI_BASE_URL") or DEFAULT_BASE_URL
        self.base_url = resolved.rstrip("/")
        self.timeout = timeout
        self._session = session or requests.Session()

        from .capabilities.management import ManagementAPI

        self.management = ManagementAPI(self)

        from .capabilities.llm import LLMAPI

        self.llm = LLMAPI(self)

        from .capabilities.ocr import OCRAPI
        from .capabilities.asr import ASRAPI

        self.ocr = OCRAPI(self)
        self.asr = ASRAPI(self)

        from .capabilities.embeddings import EmbeddingsAPI

        self.embeddings = EmbeddingsAPI(self)

        from .capabilities.rerank import RerankAPI

        self.reranker = RerankAPI(self)

        from .capabilities.tasks import TasksAPI

        self.tasks = TasksAPI(self)

    # -- URL ---------------------------------------------------------------
    def _url(self, path: str) -> str:
        return f"{self.base_url}{ROUTE_PREFIX}/{path.lstrip('/')}"

    # -- admission / envelope ---------------------------------------------
    @staticmethod
    def _raise_for_admission(resp: requests.Response) -> None:
        """Raise for 429 (too many requests) / 503 (node draining)."""
        if resp.status_code == 429:
            retry = resp.headers.get("Retry-After", "1")
            try:
                retry_after = int(retry)
            except (TypeError, ValueError):
                retry_after = 1
            raise TooManyRequestsError(retry_after=retry_after)
        if resp.status_code == 503:
            raise NodeDrainingError()

    def _unwrap(self, resp: requests.Response) -> Any:
        self._raise_for_admission(resp)
        body = resp.json()
        code = body.get("code")
        if code != SUCCESS_CODE:
            raise code_to_exception(code, body.get("message", ""))
        return body.get("data")

    # -- transport ---------------------------------------------------------
    def _send(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        """Issue a request, wrapping transport-level failures as typed errors."""
        try:
            return self._session.request(
                method, self._url(path), timeout=self.timeout, **kwargs
            )
        except requests.Timeout as exc:
            raise ZettosTimeoutError(str(exc)) from exc
        except requests.ConnectionError as exc:
            raise ZettosConnectionError(str(exc)) from exc

    def post_json(self, path: str, body: Any = None) -> Any:
        kwargs: dict[str, Any] = {}
        if body is not None:
            kwargs["json"] = body
        return self._unwrap(self._send("POST", path, **kwargs))

    def get(self, path: str, params: dict[str, str] | None = None) -> Any:
        return self._unwrap(self._send("GET", path, params=params))

    def get_raw(self, path: str, params: dict[str, str] | None = None) -> Any:
        """GET an endpoint that returns a BARE JSON body (no AISDK envelope).

        Used for /ping, which replies {"status":"pong","timestamp":...} directly
        instead of the {code,data,message} envelope. Admission control
        (429/503) is still honored.
        """
        resp = self._send("GET", path, params=params)
        self._raise_for_admission(resp)
        return resp.json()

    def post_sse(self, path: str, body: Any) -> requests.Response:
        """POST and return the raw streaming Response for SSE parsing.

        If the engine rejects before the SSE upgrade it replies with a JSON
        envelope; we detect that and raise the typed error instead.
        """
        resp = self._send(
            "POST",
            path,
            json=body,
            stream=True,
            headers={"Accept": "text/event-stream"},
        )
        self._raise_for_admission(resp)
        ctype = resp.headers.get("Content-Type", "")
        if "application/json" in ctype:
            body_json = resp.json()
            code = body_json.get("code")
            if code != SUCCESS_CODE:
                raise code_to_exception(code, body_json.get("message", ""))
        return resp

    def _inference(
        self,
        instance_id: str,
        kwargs: dict[str, Any] | None,
        request_context: dict[str, Any] | None = None,
    ) -> Any:
        body: dict[str, Any] = {"instance_id": instance_id, "kwargs": kwargs or {}}
        if request_context is not None:
            body["request_context"] = request_context
        return self.post_json("/inference", body)

    # -- convenience -------------------------------------------------------
    def ping(self) -> dict[str, Any]:
        return self.management.ping()

    def status(self, instance_id: str | None = None) -> ModelInfo | list[ModelInfo]:
        return self.management.status(instance_id)

    def inference(
        self,
        instance_id: str,
        request_context: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        """Generic escape hatch for any capability (e.g. face). kwargs become
        the engine's kwargs object.
        """
        return self._inference(instance_id, kwargs, request_context=request_context)
