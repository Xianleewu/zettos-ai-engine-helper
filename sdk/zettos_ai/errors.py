"""Exception hierarchy + AISDK code -> exception mapping.

See docs/contract/http-contract.md for the authoritative code table.
"""
from __future__ import annotations


class ZettosAIError(Exception):
    """Base for all SDK errors. Carries the AISDK code when applicable."""

    def __init__(self, message: str = "", code: int | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class ZettosConnectionError(ZettosAIError):
    """Could not reach the engine (connection refused, DNS, etc.)."""


class ZettosTimeoutError(ZettosAIError):
    """Request or task wait exceeded the timeout."""


class TooManyRequestsError(ZettosAIError):
    """HTTP 429 — admission control rejected the request."""

    def __init__(self, message: str = "too many concurrent requests", retry_after: int = 1) -> None:
        super().__init__(message, code=429)
        self.retry_after = retry_after


class NodeDrainingError(ZettosAIError):
    """HTTP 503 — node is draining."""

    def __init__(self, message: str = "node draining") -> None:
        super().__init__(message, code=503)


class AISDKFailedError(ZettosAIError):
    """20001 — generic engine failure."""


class RequestParamInvalidError(ZettosAIError):
    """20002 — request body missing / not an object / missing field."""


class ModelBusyError(ZettosAIError):
    """20003 — model busy / single-flight gate held."""


class ModelParamInvalidError(ZettosAIError):
    """20004 — kwargs field invalid."""


class ModelLoadFailedError(ZettosAIError):
    """20005 — model load failed."""


class ModelInstanceNotFoundError(ZettosAIError):
    """20006 — instance_id not found / not loaded."""


class ModelReleaseFailedError(ZettosAIError):
    """20007 — model release failed."""


class ModelFileNotFoundError(ZettosAIError):
    """20008 — model file not found."""


class LLMContextExceedLimitError(ZettosAIError):
    """20009 — prompt exceeds the model's context length."""


class NpuMemoryError(ZettosAIError):
    """20010 — failed to malloc NPU memory."""


class EngineFileNotFoundError(ZettosAIError):
    """20011 — input file not found."""


class ModelIdError(ZettosAIError):
    """20012 — model instance id is wrong."""


_CODE_MAP = {
    20001: AISDKFailedError,
    20002: RequestParamInvalidError,
    20003: ModelBusyError,
    20004: ModelParamInvalidError,
    20005: ModelLoadFailedError,
    20006: ModelInstanceNotFoundError,
    20007: ModelReleaseFailedError,
    20008: ModelFileNotFoundError,
    20009: LLMContextExceedLimitError,
    20010: NpuMemoryError,
    20011: EngineFileNotFoundError,
    20012: ModelIdError,
}


def code_to_exception(code: int, message: str = "") -> ZettosAIError:
    """Build the typed exception for an AISDK error code."""
    cls = _CODE_MAP.get(code, ZettosAIError)
    return cls(message or "", code=code)
