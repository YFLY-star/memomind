"""Semantic retriever — query the knowledge base."""

from typing import Optional
from memomind.db import get_collection, search
from memomind.rag.embeddings import embed_query


class RetrievalResult:
    def __init__(self, doc_id: str, text: str, source: str, score: float):
        self.doc_id = doc_id
        self.text = text
        self.source = source
        self.score = score

    def __repr__(self):
        return f"<Result {self.source} (score={self.score:.3f})>"


def retrieve(
    query: str,
    top_k: int = 5,
    file_type: Optional[str] = None,
) -> list[RetrievalResult]:
    """Semantic search against the knowledge base.

    Args:
        query: Natural language search query
        top_k: Number of results to return
        file_type: Optional filter by file extension (e.g., '.md')

    Returns:
        List of RetrievalResult sorted by relevance
    """
    collection = get_collection()
    query_emb = embed_query(query)

    filters = None
    if file_type:
        filters = {"file_type": file_type}

    results = search(collection, query_emb, n_results=top_k, filters=filters)

    parsed = []
    if results["ids"] and results["ids"][0]:
        for i in range(len(results["ids"][0])):
            parsed.append(RetrievalResult(
                doc_id=results["ids"][0][i],
                text=results["documents"][0][i],
                source=results["metadatas"][0][i].get("source", "unknown"),
                score=1.0 - results["distances"][0][i],
            ))

    return parsed


def format_context(results: list[RetrievalResult]) -> str:
    """Format retrieval results into a context string for the LLM."""
    parts = []
    for i, r in enumerate(results):
        parts.append(f"[来源 {i+1}: {r.source}]\n{r.text}")
    return "\n\n---\n\n".join(parts)
