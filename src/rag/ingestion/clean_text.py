"""Text cleaning utilities for ingestion.

Keep this module conservative and deterministic:
- remove doc-only glyphs (e.g. the "¶" marker)
- normalize whitespace/newlines
- avoid fancy NLP that might unexpectedly drop information

Downstream chunking/retrieval benefits from stable, readable text.
"""

from __future__ import annotations

import re


_PILCROW_CHARS = ("¶", "\xb6")  # sometimes appears as U+00B6 or raw \xb6


def clean_text(text: str) -> str:
    """Normalize and clean extracted text.

    Steps:
    1) Normalize line endings
    2) Remove doc-only glyphs (e.g. pilcrow)
    3) Replace non-breaking spaces
    4) Trim trailing spaces per-line
    5) Collapse repeated blank lines
    """

    if not text:
        return ""

    t = text.replace("\r\n", "\n").replace("\r", "\n")
    t = t.replace("\xa0", " ")
    for ch in _PILCROW_CHARS:
        t = t.replace(ch, "")

    # Strip trailing spaces line-by-line (keeps indentation inside code fences).
    t = "\n".join(line.rstrip() for line in t.split("\n"))

    # Collapse 3+ newlines to 2 newlines.
    t = re.sub(r"\n{3,}", "\n\n", t)

    return t.strip()
