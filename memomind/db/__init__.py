"""ChromaDB vector store wrapper."""

import chromadb
from chromadb.config import Settings as ChromaSettings
from memomind.config import settings


def get_collection():
    client = chromadb.PersistentClient(
        path=str(settings.chroma_path),
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    return client.get_or_create_collection(
        name="memomind_knowledge",
        metadata={"hnsw:space": "cosine"},
    )


def add_chunks(collection, chunks: list[dict]):
    """Batch-add chunks to collection.

    Each chunk dict: {id, text, metadata, embedding}
    """
    if not chunks:
        return
    collection.add(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[c["metadata"] for c in chunks],
        embeddings=[c["embedding"] for c in chunks],
    )


def search(collection, query_embedding: list[float], n_results: int = 10, filters: dict = None):
    """Semantic search over knowledge base."""
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where=filters,
    )


def get_stats(collection) -> dict:
    """Return collection statistics."""
    count = collection.count()
    return {
        "total_chunks": count,
        "collection_name": collection.name,
    }
