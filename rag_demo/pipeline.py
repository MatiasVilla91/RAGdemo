"""The RAG pipeline, tying the pieces together: build the index, retrieve, answer."""
from __future__ import annotations

from typing import Dict, List

from .config import Settings, settings
from .embeddings import get_embedder
from .generate import answer as generate_answer
from .ingest import build_chunks
from .store import VectorStore


class RagPipeline:
    def __init__(self, config: Settings = settings):
        self.config = config
        self.embedder = get_embedder(config.embedding_provider, config.embedding_model)
        self.store = VectorStore(config.qdrant_location, config.collection, self.embedder.dim)
        self._indexed = 0

    def build_index(self) -> int:
        """Read documents, chunk, embed, and load into the vector store. Returns chunk count."""
        chunks = build_chunks(self.config.data_dir, self.config.chunk_size, self.config.chunk_overlap)
        vectors = self.embedder.encode([c.text for c in chunks])
        payloads = [
            {"text": c.text, "source": c.source, "chunk_index": c.chunk_index}
            for c in chunks
        ]
        self.store.reset()
        self.store.upsert(vectors, payloads)
        self._indexed = len(chunks)
        return self._indexed

    def retrieve(self, question: str, top_k: int | None = None):
        query_vector = self.embedder.encode([question])[0]
        return self.store.search(query_vector, top_k or self.config.top_k)

    def answer(self, question: str, top_k: int | None = None) -> Dict:
        hits = self.retrieve(question, top_k)
        text = generate_answer(question, hits, self.config.llm_provider)
        sources: List[Dict] = [
            {"source": p["source"], "chunk_index": p["chunk_index"], "score": round(s, 4)}
            for p, s in hits
        ]
        return {"answer": text, "sources": sources}
