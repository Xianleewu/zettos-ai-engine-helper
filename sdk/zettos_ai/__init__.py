"""zettos_ai — Python SDK for the Zettos AI Engine local HTTP API."""

from .client import ZettosAIClient
from .errors import (
    AISDKFailedError,
    EngineFileNotFoundError,
    LLMContextExceedLimitError,
    ModelBusyError,
    ModelFileNotFoundError,
    ModelIdError,
    ModelInstanceNotFoundError,
    ModelLoadFailedError,
    ModelParamInvalidError,
    ModelReleaseFailedError,
    NodeDrainingError,
    NpuMemoryError,
    RequestParamInvalidError,
    TooManyRequestsError,
    ZettosAIError,
    ZettosConnectionError,
    ZettosTimeoutError,
)
from .models import ModelInfo, TaskStatus

__version__ = "0.1.0"

__all__ = [
    "ZettosAIClient",
    "ModelInfo",
    "TaskStatus",
    "ZettosAIError",
    "ZettosConnectionError",
    "ZettosTimeoutError",
    "TooManyRequestsError",
    "NodeDrainingError",
    "AISDKFailedError",
    "RequestParamInvalidError",
    "ModelBusyError",
    "ModelParamInvalidError",
    "ModelLoadFailedError",
    "ModelInstanceNotFoundError",
    "ModelReleaseFailedError",
    "ModelFileNotFoundError",
    "LLMContextExceedLimitError",
    "NpuMemoryError",
    "EngineFileNotFoundError",
    "ModelIdError",
]
