"""Knowledge base indexer — scan files, chunk, embed, store."""

import hashlib
import uuid
from pathlib import Path
from typing import Iterator
from memomind.config import settings
from memomind.rag.embeddings import embed_texts
from memomind.db import get_collection, add_chunks

SUPPORTED_SUFFIXES = {".md", ".txt", ".py", ".js", ".ts", ".go", ".rs", ".java", ".c", ".h", ".cpp", ".hpp", ".toml", ".yaml", ".yml", ".json"}


def iter_files(root: Path) -> Iterator[Path]:
    """Yield all supported files under root."""
    for path in root.rglob("*"):
        if path.is_file() and path.suffix in SUPPORTED_SUFFIXES:
            yield path


def chunk_text(text: str, chunk_size: int = None, chunk_overlap: int = None) -> list[str]:
    """Split text into overlapping chunks by paragraphs, then by fixed size."""
    chunk_size = chunk_size or settings.chunk_size
    chunk_overlap = chunk_overlap or settings.chunk_overlap

    paragraphs = text.split("\n\n")
    chunks = []
    current = ""

    for para in paragraphs:
        if len(current) + len(para) < chunk_size:
            current += para + "\n\n"
        else:
            if current.strip():
                chunks.append(current.strip())
            current = para + "\n\n"
            # If a single paragraph is too long, split by fixed size
            while len(current) >= chunk_size:
                chunks.append(current[:chunk_size].strip())
                current = current[chunk_size - chunk_overlap:]

    if current.strip():
        chunks.append(current.strip())

    return chunks


def file_signature(path: Path) -> str:
    """Return a content-based hash so we can detect changes."""
    raw = path.read_bytes()
    return hashlib.sha256(raw).hexdigest()


def index_directory(root: str = None, batch_size: int = 32) -> int:
    """Index all supported files in the knowledge base directory.

    Returns number of chunks indexed.
    """
    root = Path(root or settings.knowledge_base_path)
    if not root.exists():
        root.mkdir(parents=True, exist_ok=True)

    collection = get_collection()
    files = list(iter_files(root))
    total_chunks = 0
    batch = []

    print(f"📂 Scanning {root} — found {len(files)} files")

    for file_path in files:
        try:
            text = file_path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue

        chunks = chunk_text(text)
        if not chunks:
            continue

        embeddings = embed_texts(chunks)
        for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
            chunk_id = f"{file_signature(file_path)}_chunk_{i}"
            batch.append({
                "id": chunk_id,
                "text": chunk,
                "metadata": {
                    "source": str(file_path.relative_to(root)),
                    "file_type": file_path.suffix,
                    "chunk_index": i,
                },
                "embedding": emb,
            })

            if len(batch) >= batch_size:
                add_chunks(collection, batch)
                total_chunks += len(batch)
                batch = []

    # Final batch
    if batch:
        add_chunks(collection, batch)
        total_chunks += len(batch)

    print(f"✅ Indexed {total_chunks} chunks from {len(files)} files")
    return total_chunks
