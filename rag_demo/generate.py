"""Turn retrieved chunks into an answer.

If an OpenAI or Anthropic key is present we ask the LLM to answer using ONLY the
retrieved context and to cite sources. With no key, we return a grounded, citation-first
answer built straight from the top chunks — so the demo never hallucinates and always runs.
"""
from __future__ import annotations

import os
from typing import Dict, List, Tuple

Hit = Tuple[Dict, float]

SYSTEM_PROMPT = (
    "You are a precise assistant for a product's documentation. "
    "Answer the question using ONLY the context below. "
    "Cite the source of each fact inline like [source]. "
    "If the context does not contain the answer, say you don't know — do not invent anything."
)


def format_context(hits: List[Hit]) -> str:
    blocks = []
    for payload, _score in hits:
        tag = f"{payload['source']}#{payload['chunk_index']}"
        blocks.append(f"[{tag}]\n{payload['text']}")
    return "\n\n".join(blocks)


def _resolve_provider(provider: str) -> str:
    if provider in ("openai", "anthropic", "none"):
        return provider
    # "auto": pick whatever key is available, else fall back to extractive.
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    return "none"


def answer(question: str, hits: List[Hit], provider: str = "auto") -> str:
    if not hits:
        return "I couldn't find anything relevant in the documents."
    resolved = _resolve_provider(provider)
    if resolved == "openai":
        return _answer_openai(question, hits)
    if resolved == "anthropic":
        return _answer_anthropic(question, hits)
    return _answer_extractive(question, hits)


def _answer_extractive(question: str, hits: List[Hit]) -> str:
    """No LLM: return the most relevant passage verbatim with its citation."""
    payload, _score = hits[0]
    tag = f"{payload['source']}#{payload['chunk_index']}"
    snippet = payload["text"].strip()
    return (
        f"(retrieval-only mode — no LLM key set)\n\n"
        f"Most relevant passage [{tag}]:\n\n{snippet}"
    )


def _answer_openai(question: str, hits: List[Hit]) -> str:
    from openai import OpenAI

    client = OpenAI()
    context = format_context(hits)
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
        temperature=0,
    )
    return resp.choices[0].message.content.strip()


def _answer_anthropic(question: str, hits: List[Hit]) -> str:
    import anthropic

    client = anthropic.Anthropic()
    context = format_context(hits)
    resp = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest"),
        max_tokens=600,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}],
    )
    return resp.content[0].text.strip()
