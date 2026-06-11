"""LLM chat, summary, function-call, streaming, and interrupt.

Sync methods go through /inference with kwargs.prompt (string) + method.
Streaming goes through /chat_stream with kwargs.prompt (list[dict]).
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

from ..streaming import stream_tokens

if TYPE_CHECKING:
    from ..client import ZettosAIClient

_RAW_METHODS = ("function_call", "search_function")


class LLMAPI:
    def __init__(self, client: ZettosAIClient) -> None:
        self._c = client

    def _generate(
        self, instance_id: str, prompt: str, method: str, max_tokens: int
    ) -> Any:
        kwargs: dict[str, Any] = {"prompt": prompt, "method": method}
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        data = self._c._inference(instance_id, kwargs)
        if method in _RAW_METHODS:
            return data  # string or None
        return data if isinstance(data, str) else ""

    def chat(self, instance_id: str, prompt: str, max_tokens: int = 0) -> str:
        return self._generate(instance_id, prompt, "chat", max_tokens)

    def summary(self, instance_id: str, prompt: str, max_tokens: int = 0) -> str:
        return self._generate(instance_id, prompt, "summary", max_tokens)

    def function_call(
        self, instance_id: str, prompt: str, max_tokens: int = 256
    ) -> str | None:
        return self._generate(instance_id, prompt, "function_call", max_tokens)

    def search_function(
        self, instance_id: str, prompt: str, max_tokens: int = 256
    ) -> str | None:
        return self._generate(instance_id, prompt, "search_function", max_tokens)

    def chat_stream(
        self,
        instance_id: str,
        messages: list[dict[str, str]],
        max_tokens: int = 0,
        temperature: float = 0.7,
        top_p: float = 0.8,
        top_k: int = 20,
    ) -> Iterator[str]:
        """Stream chat tokens. `messages` must be a list[dict] of role/content."""
        kwargs: dict[str, Any] = {
            "prompt": messages,
            "temperature": temperature,
            "top_p": top_p,
            "top_k": top_k,
        }
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        resp = self._c.post_sse(
            "/chat_stream", {"instance_id": instance_id, "kwargs": kwargs}
        )
        return stream_tokens(resp)

    def interrupt(self, instance_id: str) -> None:
        self._c.post_json("/interrupt", {"instance_id": instance_id})
