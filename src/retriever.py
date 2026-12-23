from typing import Literal

from src.schema import DocumentChunk

SearchMode = Literal["dense_only", "bm25_only", "hybrid_rrf"]


def search_chunks(
    query: str,
    mode: SearchMode = "hybrid_rrf",
    top_k: int = 6,
    service_name: str | None = None,
    source_type: str | None = None,
) -> list[DocumentChunk]:
    raise NotImplementedError("Week 3: dense / BM25 / hybrid RRF retrieval")
