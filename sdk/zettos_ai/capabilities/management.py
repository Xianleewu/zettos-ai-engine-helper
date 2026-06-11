"""Health, status, and model lifecycle management."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..models import ModelInfo

if TYPE_CHECKING:
    from ..client import ZettosAIClient


class ManagementAPI:
    def __init__(self, client: ZettosAIClient) -> None:
        self._c = client

    def ping(self) -> dict[str, Any]:
        """GET /ping -> bare {"status":"pong","timestamp":<float>}.

        /ping is the one endpoint that does NOT use the AISDK envelope, so it
        goes through get_raw rather than get.
        """
        return self._c.get_raw("/ping")

    def status(self, instance_id: str | None = None) -> ModelInfo | list[ModelInfo]:
        """Status of one instance (POST) or all instances (GET)."""
        if instance_id is None:
            data = self._c.get("/status")
            return [ModelInfo.from_dict(d) for d in data]
        data = self._c.post_json("/status", {"instance_id": instance_id})
        return ModelInfo.from_dict(data)

    def list_model_configs(self) -> list[dict[str, Any]]:
        """GET /list_model_configs -> [{"model_type","memory_usage"}]."""
        return self._c.get("/list_model_configs")

    def engine_snapshot(self) -> dict[str, Any]:
        """GET /engine_snapshot -> large nested telemetry dict."""
        return self._c.get("/engine_snapshot")

    def reset(self) -> None:
        """POST /reset — unload all models (always succeeds)."""
        self._c.post_json("/reset")

    def load_model(self, models: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """POST /load_model with a list of model specs.

        models: list of dicts, each at least {"model_type": "..."}; optional
        model_path/backend/device/core/version. Returns
        [{"model_type","instance_id"}].
        """
        return self._c.post_json("/load_model", list(models))

    def reload_model(self, instance_id: str, **fields: Any) -> dict[str, Any]:
        """POST /reload_model. One of pipeline_string/pipeline_config_path/
        pipeline plus optional meta + drain_timeout_ms passed via fields.
        """
        body: dict[str, Any] = {"instance_id": instance_id}
        body.update(fields)
        return self._c.post_json("/reload_model", body)

    def release_model(self, instance_ids: list[str]) -> None:
        """POST /release_model with a list of instance ids (best-effort)."""
        self._c.post_json(
            "/release_model", [{"instance_id": i} for i in instance_ids]
        )

    def resize_model_pool(
        self, instance_id: str, stage_id: str, max_instances: int
    ) -> dict[str, Any]:
        return self._c.post_json(
            "/resize_model_pool",
            {
                "instance_id": instance_id,
                "stage_id": stage_id,
                "max_instances": max_instances,
            },
        )

    def resize_stage_workers(
        self, instance_id: str, stage_id: str, active_workers: int
    ) -> dict[str, Any]:
        return self._c.post_json(
            "/resize_stage_workers",
            {
                "instance_id": instance_id,
                "stage_id": stage_id,
                "active_workers": active_workers,
            },
        )
