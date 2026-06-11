"""Embedding capabilities: text / image / video / rag_text / caption."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._common import extract_vector, file_kwargs

if TYPE_CHECKING:
    from ..client import ZettosAIClient


class EmbeddingsAPI:
    def __init__(self, client: ZettosAIClient) -> None:
        self._c = client

    def text(self, instance_id: str, text: str) -> list[float]:
        """Text embedding -> list[float]."""
        return extract_vector(self._c._inference(instance_id, {"text": text}))

    def image(
        self,
        instance_id: str,
        source_path: str | None = None,
        base64: str | None = None,
    ) -> list[float]:
        """Image embedding -> list[float]."""
        return extract_vector(
            self._c._inference(instance_id, file_kwargs(source_path, base64))
        )

    def video(
        self,
        instance_id: str,
        source_path: str,
        chunk: tuple[float, float] | None = None,
        num_frames: int = 0,
    ) -> list[float]:
        """Video embedding -> list[float]. chunk = (start_sec, end_sec)."""
        kwargs: dict[str, Any] = {"source_path": source_path}
        if chunk is not None:
            kwargs["chunk"] = list(chunk)
        if num_frames:
            kwargs["num_frames"] = num_frames
        return extract_vector(self._c._inference(instance_id, kwargs))

    def rag_text(
        self,
        instance_id: str,
        text: str | None = None,
        source_path: str | None = None,
    ) -> list[float]:
        """RAG text embedding -> list[float]. Provide text or source_path."""
        kwargs: dict[str, Any] = {}
        if text is not None:
            kwargs["text"] = text
        if source_path is not None:
            kwargs["source_path"] = source_path
        return extract_vector(self._c._inference(instance_id, kwargs))

    def caption(
        self,
        instance_id: str,
        source_path: str | None = None,
        base64: str | None = None,
    ) -> Any:
        """Caption embedding -> raw pipeline dict (caption + embedding)."""
        return self._c._inference(instance_id, file_kwargs(source_path, base64))
