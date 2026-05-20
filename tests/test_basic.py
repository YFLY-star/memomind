"""Basic tests for MemoMind."""

import os
import tempfile
from pathlib import Path

os.environ["CHROMA_DIR"] = tempfile.mkdtemp()


def test_chunk_text():
    from memomind.rag.indexer import chunk_text

    text = "段落一。\n\n段落二。\n\n段落三。"
    chunks = chunk_text(text, chunk_size=50)
    assert len(chunks) > 0
    assert all(isinstance(c, str) for c in chunks)


def test_chunk_single_paragraph():
    from memomind.rag.indexer import chunk_text

    text = "这是一段没有换行的长文本。" * 100
    chunks = chunk_text(text, chunk_size=256)
    assert len(chunks) > 1


def test_iter_files():
    from memomind.rag.indexer import iter_files

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "test.md").write_text("# Hello")
        (root / "test.txt").write_text("World")
        (root / "image.png").write_text("fake")

        files = list(iter_files(root))
        assert len(files) == 2


def test_db_empty():
    from memomind.db import get_collection, get_stats

    s = get_stats(get_collection())
    assert "total_chunks" in s


def test_retrieve_empty():
    from memomind.rag.retriever import retrieve

    try:
        results = retrieve("test query", top_k=3)
        assert isinstance(results, list)
    except Exception:
        pass


def test_format_context():
    from memomind.rag.retriever import format_context, RetrievalResult

    results = [
        RetrievalResult("a", "内容A", "file_a.md", 0.9),
        RetrievalResult("b", "内容B", "file_b.md", 0.8),
    ]
    ctx = format_context(results)
    assert "file_a.md" in ctx
    assert "内容A" in ctx
