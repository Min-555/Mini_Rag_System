"""Extract narrative (non-API) text from Python docs HTML.

The Python docs are Sphinx-generated pages. They usually contain:
- <dl class="py ..."> blocks for API symbols (functions/classes/methods)
- <section> blocks with headings for narrative content

This module extracts *narrative* sections and intentionally removes API <dl>
blocks so they don't duplicate `extract_symbols` output.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from bs4 import BeautifulSoup

from src.rag.ingestion.clean_text import clean_text
from src.rag.ingestion.selectors import MAIN_CONTAINER, SYMBOL_TAGS


@dataclass(frozen=True)
class NarrativeSection:
    """One narrative section from a docs page."""

    section_id: str
    title: str
    text: str


def _pick_root(soup: BeautifulSoup):
    """Pick a stable root for extraction.

    Most docs pages have:
      div.documentwrapper > div.body
    """

    root = soup.select_one(f"{MAIN_CONTAINER} div.body")
    if root is None:
        root = soup.select_one(MAIN_CONTAINER)
    return root or soup


def _heading_text(section) -> str:
    h = section.find(["h1", "h2", "h3", "h4"])
    if not h:
        return ""
    return h.get_text(" ", strip=True)


def _section_to_text(section) -> str:
    """Convert a section node to clean text.

    Notes:
    - We remove SYMBOL_TAGS (<dl class="py ...">) blocks.
    - We keep code blocks, but render them as fenced blocks to preserve structure.
    """

    # Work on a copy to avoid mutating the caller's soup.
    local = BeautifulSoup(str(section), "html.parser")

    # Remove API symbol definition blocks; those are handled by extract_symbols.
    for dl in local.select(SYMBOL_TAGS):
        dl.decompose()

    # Remove headerlink anchors if still present.
    for a in local.select("a.headerlink"):
        a.decompose()

    # Render code blocks in a stable text form.
    for pre in local.select("div.highlight pre"):
        code = pre.get_text("\n", strip=False).strip("\n")
        pre.replace_with(f"\n```text\n{code}\n```\n")

    # Fallback: any remaining <pre>
    for pre in local.select("pre"):
        code = pre.get_text("\n", strip=False).strip("\n")
        pre.replace_with(f"\n```text\n{code}\n```\n")

    text = local.get_text("\n", strip=True)
    return clean_text(text)


def extract_narrative_sections(soup: BeautifulSoup) -> list[NarrativeSection]:
    """Extract narrative sections from a page soup."""

    root = _pick_root(soup)

    # Prefer top-level <section> blocks (avoid duplicates from nested sections).
    sections = [
        s
        for s in root.select("section")
        if s.get("id") and s.find_parent("section") is None
    ]

    if not sections:
        # Some pages may not use <section>. Treat the whole body as one section.
        text = _section_to_text(root)
        title = ""
        return [NarrativeSection(section_id="", title=title, text=text)] if text else []

    out: list[NarrativeSection] = []
    for s in sections:
        sec_id = s.get("id", "")
        title = clean_text(_heading_text(s))
        text = _section_to_text(s)

        # Skip near-empty outputs.
        if not text or len(text) < 40:
            continue

        out.append(NarrativeSection(section_id=sec_id, title=title, text=text))

    return out
