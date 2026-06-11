"""MCP server exposing the local Zettos AI Engine to MCP clients.

Reuses the `zettos_ai` SDK as the transport layer. Configure the engine via the
ZETTOS_AI_BASE_URL env var (default http://127.0.0.1:5000).

Run (stdio transport, the default for Claude Code / Cursor):
    python server.py
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from mcp.server.fastmcp import FastMCP

from zettos_ai import ZettosAIClient, ZettosAIError

mcp = FastMCP("zettos-ai")
_client = ZettosAIClient()


def _err(exc: ZettosAIError) -> dict[str, Any]:
    return {"error": f"[{exc.code}] {exc.message}"}


@mcp.tool()
def engine_status() -> Any:
    """List the AI model instances currently loaded on the device."""
    try:
        return [asdict(info) for info in _client.status()]
    except ZettosAIError as exc:
        return _err(exc)


@mcp.tool()
def list_model_types() -> Any:
    """List the model types this engine can run, with rough memory needs."""
    try:
        return _client.management.list_model_configs()
    except ZettosAIError as exc:
        return _err(exc)


@mcp.tool()
def load_model(model_type: str, model_path: str = "") -> Any:
    """Load a model on the device. model_path is optional (engine uses its
    config default when omitted). Returns the new instance id."""
    spec: dict[str, Any] = {"model_type": model_type}
    if model_path:
        spec["model_path"] = model_path
    try:
        return _client.management.load_model([spec])
    except ZettosAIError as exc:
        return _err(exc)


@mcp.tool()
def chat(instance_id: str, prompt: str, max_tokens: int = 256) -> Any:
    """Chat with the device's local LLM. instance_id must be a loaded LLM."""
    try:
        return _client.llm.chat(instance_id, prompt, max_tokens=max_tokens)
    except ZettosAIError as exc:
        return _err(exc)


@mcp.tool()
def ocr(instance_id: str, source_path: str) -> Any:
    """Run OCR on an image. source_path is a path ON THE DEVICE."""
    try:
        return _client.ocr.recognize(instance_id, source_path=source_path)
    except ZettosAIError as exc:
        return _err(exc)


@mcp.tool()
def transcribe(instance_id: str, source_path: str) -> Any:
    """Transcribe audio/video. source_path is a path ON THE DEVICE."""
    try:
        return _client.asr.transcribe(instance_id, source_path=source_path)
    except ZettosAIError as exc:
        return _err(exc)


@mcp.tool()
def embed_text(instance_id: str, text: str) -> Any:
    """Embed text into a vector. Returns {dim, vector}."""
    try:
        vector = _client.embeddings.text(instance_id, text)
        return {"dim": len(vector), "vector": vector}
    except ZettosAIError as exc:
        return _err(exc)


@mcp.tool()
def rerank(query: str, candidates: list[str]) -> Any:
    """RAG rerank (no model needed). Fuses candidate chunks and returns a
    ready-to-use prompt plus the selected chunks."""
    vec_list = [
        {"text": text, "score": 1.0 - i * 0.01, "file_id": i}
        for i, text in enumerate(candidates)
    ]
    try:
        return _client.reranker.rerank(query, vec_list=vec_list)
    except ZettosAIError as exc:
        return _err(exc)


if __name__ == "__main__":
    mcp.run()
