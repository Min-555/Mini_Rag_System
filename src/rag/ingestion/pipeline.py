"""Ingestion pipeline wiring.

reader -> soup -> symbols + narrative -> chunks

This module does not do embedding/indexing; it just produces normalized
structures that later stages can store/encode.
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from src.rag.ingestion.chunking import narrative_sections_to_chunks
from src.rag.ingestion.extract_narrative import extract_narrative_sections
from src.rag.ingestion.extract_symbols import extract_symbols_from_soup
from src.rag.ingestion.html_reader import read_html_file
from src.rag.ingestion.models import Chunk, SymbolDoc


def symbol_docs_to_chunks(symbols: list[SymbolDoc], *, page_title: str, source: str) -> list[Chunk]:
    """Convert SymbolDoc items into Chunk objects (1 symbol -> 1 chunk)."""

    out: list[Chunk] = []
    for s in symbols:
        parts = [s.signature.strip(), s.doc.strip()]
        if s.code_blocks:
            for code in s.code_blocks:
                code = code.strip("\n")
                if code:
                    parts.append(f"```text\n{code}\n```")

        content = "\n\n".join(p for p in parts if p)
        if not content:
            continue

        out.append(
            Chunk(
                content=content,
                metadata={
                    "type": "symbol",
                    "url": s.url,
                    "title": page_title,
                    "qualified_name": s.qualified_name,
                    "kind": s.kind,
                    "signature": s.signature,
                    "source": source,
                },
            )
        )
    return out


def ingest_file(path: Path, *, base_url: str = "https://docs.python.org/3/") -> dict:
    """Ingest one local HTML page into symbols + chunks."""

    page = read_html_file(path, base_url=base_url)

    symbols = extract_symbols_from_soup(page.soup, page.page_url)
    narrative_sections = extract_narrative_sections(page.soup)

    narrative_chunks = narrative_sections_to_chunks(
        narrative_sections,
        page_url=page.page_url,
        page_title=page.title,
        source=str(path),
    )
    symbol_chunks = symbol_docs_to_chunks(symbols, page_title=page.title, source=str(path))

    return {
        "source": str(path),
        "url": page.page_url,
        "title": page.title,
        "symbols": symbols,
        "chunks": narrative_chunks + symbol_chunks,
    }


def ingest_files(paths: list[Path], *, base_url: str = "https://docs.python.org/3/") -> dict:
    """Ingest multiple HTML pages."""

    all_symbols: list[SymbolDoc] = []
    all_chunks: list[Chunk] = []

    for p in paths:
        r = ingest_file(p, base_url=base_url)
        all_symbols.extend(r["symbols"])
        all_chunks.extend(r["chunks"])

    return {"symbols": all_symbols, "chunks": all_chunks}
