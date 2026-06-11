"""Typed result objects for well-defined response shapes.

Pipeline-specific payloads (OCR/ASR/caption/face) stay as raw dicts.
"""
from __future__ import annotations

from dataclasses import dataclass

_TERMINAL_STATES = ("completed", "failed", "cancelled")


@dataclass(frozen=True)
class ModelInfo:
    """One entry from /status."""

    instance_id: str
    model_type: str
    status: int  # 0 = idle, 1 = busy

    @classmethod
    def from_dict(cls, d: dict) -> ModelInfo:
        return cls(
            instance_id=d.get("instance_id", ""),
            model_type=d.get("model_type", ""),
            status=int(d.get("status", 0)),
        )


@dataclass(frozen=True)
class TaskStatus:
    """Response shape from /task_status."""

    task_id: str
    status: str  # pending | running | completed | failed | cancelled
    progress: float = -1.0
    error: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> TaskStatus:
        return cls(
            task_id=d.get("task_id", ""),
            status=d.get("status", ""),
            progress=float(d.get("progress", -1.0)),
            error=d.get("error", ""),
        )

    def is_terminal(self) -> bool:
        return self.status in _TERMINAL_STATES
