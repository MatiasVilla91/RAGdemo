"""Configuration, read from environment variables with sensible defaults."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    embedding_provider: str = os.getenv("EMBEDDING_PROVIDER", "sentence-transformers")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "500"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "80"))
    top_k: int = int(os.getenv("TOP_K", "4"))
    collection: str = os.getenv("QDRANT_COLLECTION", "demo")
    qdrant_location: str = os.getenv("QDRANT_LOCATION", ":memory:")
    data_dir: str = os.getenv("DATA_DIR", os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "docs"))
    llm_provider: str = os.getenv("LLM_PROVIDER", "auto")  # auto | openai | anthropic | none


settings = Settings()
