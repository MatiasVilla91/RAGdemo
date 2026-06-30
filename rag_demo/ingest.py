"""Load documents from disk and split them into retrievable chunks.

Chunks respect paragraph boundaries and are packed into ~chunk_size windows with a
small overlap, so each chunk stays a coherent, self-contained unit to cite.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Chunk:
    text: str
    source: str
    chunk_index: int


def load_documents(data_dir: str) -> List[Tuple[str, str]]:
    """Return a list of (relative_path, text) for every .md/.txt under data_dir."""
    docs: List[Tuple[str, str]] = []
    for root, _, files in os.walk(data_dir):
        for name in sorted(files):
            if name.endswith((".md", ".txt")):
                path = os.path.join(root, name)
                with open(path, encoding="utf-8") as fh:
                    docs.append((os.path.relpath(path, data_dir), fh.read()))
    return docs


def chunk_text(text: str, source: str, chunk_size: int, overlap: int) -> List[Chunk]:
    """Pack paragraphs into windows of about chunk_size characters with char overlap."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: List[str] = []
    buf = ""
    for para in paragraphs:
        if buf and len(buf) + len(para) + 1 > chunk_size:
            chunks.append(buf.strip())
            tail = buf[-overlap:] if overlap else ""
            buf = (tail + " " + para).strip()
        else:
            buf = (buf + "\n" + para).strip() if buf else para
    if buf.strip():
        chunks.append(buf.strip())
    return [Chunk(text=c, source=source, chunk_index=i) for i, c in enumerate(chunks)]


def build_chunks(data_dir: str, chunk_size: int, overlap: int) -> List[Chunk]:
    chunks: List[Chunk] = []
    for source, text in load_documents(data_dir):
        chunks.extend(chunk_text(text, source, chunk_size, overlap))
    return chunks
