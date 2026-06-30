"""Minimal FastAPI service exposing the RAG pipeline.

    uvicorn api:app --reload
    curl -X POST localhost:8000/query -H 'content-type: application/json' \
         -d '{"question": "What are the rate limits?"}'
"""
from __future__ import annotations

from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

from rag_demo.pipeline import RagPipeline

app = FastAPI(title="RAG demo", version="0.1.0")
rag = RagPipeline()


@app.on_event("startup")
def _build_index() -> None:
    n = rag.build_index()
    print(f"Indexed {n} chunks.")


class Query(BaseModel):
    question: str
    top_k: Optional[int] = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/query")
def query(q: Query) -> dict:
    return rag.answer(q.question, q.top_k)
