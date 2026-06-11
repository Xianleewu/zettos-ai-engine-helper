"""OCR recognition."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._common import file_kwargs

if TYPE_CHECKING:
    from ..client import ZettosAIClient


class OCRAPI:
    def __init__(self, client: ZettosAIClient) -> None:
        self._c = client

    def recognize(
        self,
        instance_id: str,
        source_path: str | None = None,
        base64: str | None = None,
    ) -> Any:
        """OCR an image/document. Returns the pipeline dict (e.g. {text, lines})."""
        return self._c._inference(instance_id, file_kwargs(source_path, base64))
