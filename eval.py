"""A tiny retrieval-quality harness.

Retrieval quality is what makes or breaks a RAG system — if you fetch the wrong chunk,
no LLM can save the answer. This measures whether the expected source document shows up
in the retrieved results, with a small hand-labelled golden set.

    python eval.py
"""
from __future__ import annotations

from rag_demo.pipeline import RagPipeline

# (question, expected source document)
GOLDEN = [
    ("How do I authenticate with the API?", "authentication.md"),
    ("What are the rate limits on the free plan?", "rate-limits.md"),
    ("Which plan includes webhooks?", "plans-and-pricing.md"),
    ("How do I upload a file?", "getting-started.md"),
    ("What does error 429 mean?", "errors.md"),
    ("How do I verify a webhook signature?", "webhooks.md"),
]


def main() -> None:
    rag = RagPipeline()
    rag.build_index()

    hit_at_1 = 0
    hit_at_3 = 0
    for question, expected in GOLDEN:
        hits = rag.retrieve(question, top_k=3)
        sources = [payload["source"] for payload, _ in hits]
        if sources and sources[0] == expected:
            hit_at_1 += 1
        if expected in sources:
            hit_at_3 += 1
        mark = "ok " if (sources and sources[0] == expected) else "miss"
        print(f"[{mark}] {question}  ->  {sources[0] if sources else '(none)'}")

    n = len(GOLDEN)
    print()
    print(f"hit@1: {hit_at_1}/{n} = {hit_at_1 / n:.0%}")
    print(f"hit@3: {hit_at_3}/{n} = {hit_at_3 / n:.0%}")


if __name__ == "__main__":
    main()
