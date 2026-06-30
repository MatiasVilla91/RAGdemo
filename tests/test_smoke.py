"""Smoke tests that run with zero heavy dependencies (hashing embedder, in-memory Qdrant)."""
from __future__ import annotations

from dataclasses import replace

from rag_demo.config import settings
from rag_demo.ingest import chunk_text
from rag_demo.pipeline import RagPipeline

TEST_CONFIG = replace(settings, embedding_provider="hashing")


def test_chunking_respects_size():
    text = "para one.\n\n" + ("word " * 200) + "\n\npara three."
    chunks = chunk_text(text, "doc.md", chunk_size=300, overlap=40)
    assert len(chunks) >= 2
    assert all(c.source == "doc.md" for c in chunks)
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))


def test_pipeline_indexes_and_retrieves():
    rag = RagPipeline(TEST_CONFIG)
    n = rag.build_index()
    assert n > 0
    hits = rag.retrieve("how do I authenticate", top_k=3)
    assert hits, "expected at least one retrieved chunk"
    payload, score = hits[0]
    assert {"text", "source", "chunk_index"} <= set(payload)


def test_answer_has_sources():
    rag = RagPipeline(TEST_CONFIG)
    rag.build_index()
    result = rag.answer("how do I authenticate", top_k=3)
    assert "answer" in result and result["sources"]
