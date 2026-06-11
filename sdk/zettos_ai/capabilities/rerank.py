"""RAG reranking (RRF fusion of vector + BM25 candidate lists)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..client import ZettosAIClient


class RerankAPI:
    def __init__(self, client: ZettosAIClient) -> None:
        self._c = client

    def rerank(
        self,
        query: str,
        vec_list: list[dict[str, Any]] | None = None,
        bm25_list: list[dict[str, Any]] | None = None,
        model_type: int = 1,
    ) -> dict[str, Any]:
        """Fuse vector + BM25 candidates. Returns {"prompt","files"}."""
        body: dict[str, Any] = {
            "query": query,
            "vec_list": list(vec_list) if vec_list else [],
            "bm25_list": list(bm25_list) if bm25_list else [],
            "model_type": model_type,
        }
        return self._c.post_json("/rerank", body)
