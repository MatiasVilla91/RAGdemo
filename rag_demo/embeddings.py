"""Pluggable text embeddings.

Default provider is sentence-transformers (real semantic quality, runs locally, free).
If it isn't installed we fall back to a zero-dependency hashing embedder so the demo
still runs anywhere — a deliberate "works out of the box" tradeoff, not the recommended
setup for production retrieval.
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import List


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _l2_normalize(vec: List[float]) -> List[float]:
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


class Embedder:
    dim: int

    def encode(self, texts: List[str]) -> List[List[float]]:  # pragma: no cover - interface
        raise NotImplementedError


class HashingEmbedder(Embedder):
    """Deterministic bag-of-words hashed into a fixed-size vector. No dependencies."""

    def __init__(self, dim: int = 384):
        self.dim = dim

    def encode(self, texts: List[str]) -> List[List[float]]:
        out: List[List[float]] = []
        for text in texts:
            vec = [0.0] * self.dim
            for token in _tokenize(text):
                idx = int(hashlib.md5(token.encode()).hexdigest(), 16) % self.dim
                vec[idx] += 1.0
            out.append(_l2_normalize(vec))
        return out


class SentenceTransformerEmbedder(Embedder):
    """Real semantic embeddings via sentence-transformers."""

    def __init__(self, model_name: str):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name)
        self.dim = self.model.get_sentence_embedding_dimension()

    def encode(self, texts: List[str]) -> List[List[float]]:
        vectors = self.model.encode(texts, normalize_embeddings=True)
        return [list(map(float, v)) for v in vectors]


def get_embedder(provider: str, model_name: str) -> Embedder:
    if provider == "hashing":
        return HashingEmbedder()
    if provider == "sentence-transformers":
        try:
            return SentenceTransformerEmbedder(model_name)
        except Exception as exc:  # noqa: BLE001 - graceful fallback by design
            print(
                f"[embeddings] sentence-transformers unavailable ({exc}). "
                f"Falling back to the hashing embedder — install requirements for real quality."
            )
            return HashingEmbedder()
    raise ValueError(f"unknown embedding provider: {provider!r}")
