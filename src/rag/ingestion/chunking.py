"""Chunking for ingestion.

We use a simple character-based chunker (no tokenizer dependency).
Strategy:
- split on paragraph boundaries when possible
- enforce a max char size per chunk
- add small overlap to improve recall across chunk boundaries
"""

from __future__ import annotations

import re
from typing import Iterable

from src.rag.ingestion.models import Chunk
from src.rag.ingestion.clean_text import clean_text
from src.rag.ingestion.extract_narrative import NarrativeSection


def chunk_text(text: str, *, max_chars: int = 1200, overlap: int = 120) -> list[str]:
    """Split text into chunks of roughly `max_chars` with a small overlap."""

    t = clean_text(text)
    if not t:
        return []

    # Paragraph-aware splitting.
    paras = [p.strip() for p in re.split(r"\n{2,}", t) if p.strip()]

    chunks: list[str] = []
    buf: list[str] = []
    buf_len = 0

    def flush() -> None:
        nonlocal buf, buf_len
        if not buf:
            return
        chunk = "\n\n".join(buf).strip()
        if chunk:
            chunks.append(chunk)
        buf = []
        buf_len = 0

    for p in paras:
        # If a single paragraph is huge, split hard.
        if len(p) > max_chars:
            flush()
            start = 0
            while start < len(p):
                end = min(len(p), start + max_chars)
                chunks.append(p[start:end].strip())
                start = max(0, end - overlap)
            continue

        if buf_len + len(p) + (2 if buf else 0) > max_chars:
            flush()

        buf.append(p)
        buf_len += len(p) + (2 if buf_len else 0)

    flush()

    # Add overlap between chunks (character tail) to smooth boundaries.
    if overlap > 0 and len(chunks) > 1:
        out: list[str] = [chunks[0]]
        for prev, cur in zip(chunks, chunks[1:]):
            tail = prev[-overlap:] if len(prev) > overlap else prev
            out.append((tail + "\n" + cur).strip())
        return out

    return chunks


def narrative_sections_to_chunks(
    sections: Iterable[NarrativeSection],
    *,
    page_url: str,
    page_title: str,
    source: str,
    max_chars: int = 1200,
    overlap: int = 120,
) -> list[Chunk]:
    """Convert narrative sections to Chunk objects."""

    out: list[Chunk] = []
    for sec in sections:
        # Put section title in content to help retrieval.
        header = sec.title.strip()
        full_text = (header + "\n\n" + sec.text).strip() if header else sec.text

        for i, part in enumerate(chunk_text(full_text, max_chars=max_chars, overlap=overlap)):
            out.append(
                Chunk(
                    content=part,
                    metadata={
                        "type": "narrative",
                        "url": page_url,
                        "title": page_title,
                        "section_id": sec.section_id,
                        "section_title": sec.title,
                        "source": source,
                        "chunk_index": i,
                    },
                )
            )

    return out
