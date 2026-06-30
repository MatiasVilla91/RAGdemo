"""Ask a question from the terminal.

    python cli.py "How do I authenticate with the API?"
"""
from __future__ import annotations

import sys

from rag_demo.pipeline import RagPipeline


def main() -> None:
    question = " ".join(sys.argv[1:]).strip() or "How do I authenticate with the API?"

    rag = RagPipeline()
    n = rag.build_index()
    print(f"Indexed {n} chunks from the docs.\n")

    result = rag.answer(question)
    print(f"Q: {question}\n")
    print(result["answer"], "\n")
    print("Sources:")
    for s in result["sources"]:
        print(f"  - {s['source']} #{s['chunk_index']}  (score {s['score']})")


if __name__ == "__main__":
    main()
