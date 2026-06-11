"""Automatic speech recognition."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._common import file_kwargs

if TYPE_CHECKING:
    from ..client import ZettosAIClient


class ASRAPI:
    def __init__(self, client: ZettosAIClient) -> None:
        self._c = client

    def transcribe(
        self,
        instance_id: str,
        source_path: str | None = None,
        word_timestamp: bool = True,
        base64: str | None = None,
    ) -> Any:
        """Transcribe audio/video. Returns {text, segments,...} or {} when skipped."""
        kwargs = file_kwargs(source_path, base64)
        kwargs["word_timestamp"] = word_timestamp
        return self._c._inference(instance_id, kwargs)
