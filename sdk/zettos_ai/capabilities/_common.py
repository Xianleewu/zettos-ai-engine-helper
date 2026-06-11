"""Shared helpers for capability modules."""

from __future__ import annotations

from typing import Any


def extract_vector(data: Any) -> list[float]:
    """Pull the embedding list out of an inference response.

    Accepts {"vector":[...]} or a bare list (contract: embeddings return
    {"vector":[...]}).
    """
    if isinstance(data, dict):
        return data.get("vector", [])
    if isinstance(data, list):
        return data
    return []


def file_kwargs(source_path: str | None, base64: str | None) -> dict[str, str]:
    """Build kwargs for file-input capabilities (OCR/ASR/image/...).

    Exactly one of source_path / base64 must be provided.
    """
    if source_path:
        return {"source_path": source_path}
    if base64:
        return {"base64": base64}
    raise ValueError("either source_path or base64 is required")
