# RAG demo — retrieval-augmented Q&A with citations

A small, readable Retrieval-Augmented Generation pipeline over a set of documents. Ask a
question in natural language and get an answer grounded in the source docs, **with citations**.

It runs out of the box: no Docker, no database server, and no API key required. Built with
Python, Qdrant, and FastAPI.

```
$ python cli.py "Which plan includes webhooks?"
Indexed 14 chunks from the docs.

Q: Which plan includes webhooks?

Webhooks are available on the Pro and Scale plans. [plans-and-pricing.md#1]

Sources:
  - plans-and-pricing.md #1  (score 0.71)
  - webhooks.md #0           (score 0.63)
```

## Why this exists

Most RAG demos hide the parts that actually matter in production: how documents are chunked,
how retrieval is measured, and what happens when the model has no grounding. This repo keeps
the pipeline tiny and explicit so each of those decisions is visible.

## What it shows

- **The full RAG loop** — ingest → chunk → embed → store in a vector DB → retrieve → answer.
- **Citations** — every answer points back to the exact source chunk it used.
- **Hallucination control** — the model is instructed to answer *only* from retrieved context;
  with no LLM key it returns the grounded passage verbatim instead of guessing.
- **A retrieval-quality eval** — `eval.py` measures hit@1 / hit@3 against a golden set, because
  retrieval quality is what makes or breaks a RAG system.
- **Graceful degradation** — runs with real semantic embeddings if available, or a zero-dependency
  fallback if not; runs with an LLM if a key is set, or retrieval-only if not.

## Quickstart

```bash
pip install -r requirements.txt
python cli.py "What are the rate limits?"
```

In a hurry, or no GPU? Skip the heavy ML install and use the zero-dependency embedder:

```bash
pip install qdrant-client
EMBEDDING_PROVIDER=hashing python cli.py "What are the rate limits?"
```

(The hashing embedder is keyword-based — fine for a smoke test. Install
`sentence-transformers` for the semantic retrieval the demo is really about.)

Want LLM-written answers? Add a key and it's picked up automatically:

```bash
export OPENAI_API_KEY=...      # or ANTHROPIC_API_KEY=...
python cli.py "How do I verify a webhook signature?"
```

Run it as an API:

```bash
uvicorn api:app --reload
curl -X POST localhost:8000/query -H 'content-type: application/json' \
     -d '{"question": "What does error 429 mean?"}'
```

Check retrieval quality:

```bash
python eval.py
```

## How it works

1. **Ingest & chunk** (`rag_demo/ingest.py`) — documents are split on paragraph boundaries and
   packed into ~500-character windows with a small overlap, so each chunk stays a coherent unit
   worth citing rather than an arbitrary text window.
2. **Embed** (`rag_demo/embeddings.py`) — each chunk becomes a vector. Default is
   `sentence-transformers` (local, free); a hashing embedder is the no-dependency fallback.
3. **Store** (`rag_demo/store.py`) — vectors go into Qdrant. In-memory by default, or point it at
   a real Qdrant server with `QDRANT_LOCATION`.
4. **Retrieve** (`rag_demo/pipeline.py`) — the question is embedded and matched by cosine
   similarity to the top-k chunks.
5. **Answer** (`rag_demo/generate.py`) — the chunks are passed to an LLM with a strict
   "answer only from this context and cite it" prompt; without a key, the top chunk is returned
   verbatim with its citation.

## Engineering decisions

- **Chunk on structure, not on a fixed window.** Aligning chunks with paragraphs keeps citations
  meaningful — a returned source maps to a real, readable passage.
- **In-memory vector store by default.** Zero setup to try it; one env var to switch to a real
  Qdrant cluster. The store is wrapped behind a small interface so the rest of the code doesn't change.
- **Retrieval is evaluated, not assumed.** `eval.py` makes retrieval quality a number you can
  watch as you change chunking, the embedding model, or top-k.
- **No hard dependency on paid services.** Embeddings and the LLM are both pluggable with sane
  fallbacks, so the demo runs for anyone, and the same seams are where you'd swap in production providers.

## Project structure

```
rag-demo/
├── data/docs/          # sample corpus (a fictional product's documentation)
├── rag_demo/
│   ├── ingest.py       # load + chunk
│   ├── embeddings.py   # pluggable embedder (sentence-transformers | hashing)
│   ├── store.py        # Qdrant wrapper
│   ├── generate.py     # LLM answer with citations (+ no-key fallback)
│   ├── pipeline.py     # build_index / retrieve / answer
│   └── config.py       # env-driven settings
├── cli.py              # ask from the terminal
├── api.py              # FastAPI /query endpoint
├── eval.py             # hit@1 / hit@3 retrieval eval
└── tests/              # smoke tests (no heavy deps)
```

## Notes & limitations

This is a focused demo, not a production system. To take it further you'd add: a reranker after
first-stage retrieval, hybrid (keyword + vector) search, metadata filtering, chunk-level
deduplication, answer-faithfulness evaluation, and persistence/observability around the store.
The structure here is meant to make those additions obvious.

## Swap in your own documents

Drop `.md` or `.txt` files into `data/docs/` (or point `DATA_DIR` somewhere else), re-run, and
ask away.
