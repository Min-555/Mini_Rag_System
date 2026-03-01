"""HTML reader for ingestion.

This module intentionally stays *dumb* and predictable:
- Read HTML (usually from data/raw/*.html)
- Parse it into BeautifulSoup
- Remove obvious non-content noise (nav/sidebar/footer/header links)
- Provide basic page metadata (title + canonical URL)

Downstream extractors (e.g. extract_symbols / extract_narrative) should focus on
*content selection* and *semantics*; this reader focuses on *I/O + cleanup*.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup, FeatureNotFound

from src.config import RAW_DIR
from src.rag.ingestion.selectors import IGNORE_ELEMENTS

logger = logging.getLogger("rag-stdlib.ingestion.html_reader")


@dataclass(frozen=True)
class HtmlPage:
    """A normalized representation of one HTML doc page."""

    source: str # Where we read the HTML from (absolute local path or URL).
    page_url: str # Canonical URL to use in metadata and for symbol URLs.
    title: str
    soup: BeautifulSoup # Parsed and cleaned HTML tree.


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def make_soup(html: str) -> BeautifulSoup:
    try:
        return BeautifulSoup(html, "lxml")
    except FeatureNotFound:
        return BeautifulSoup(html, "html.parser")


def doc_title(soup: BeautifulSoup) -> str:
    """Extract a readable page title."""

    h1 = soup.find("h1")
    if h1:
        return h1.get_text(" ", strip=True)
    title = soup.find("title")
    return title.get_text(" ", strip=True) if title else ""


def strip_noise(soup: BeautifulSoup) -> None:
    """Remove obvious non-content elements in-place.

    This is intentionally conservative: only removes elements listed in
    `selectors.IGNORE_ELEMENTS`.

    Note: this is not the same as narrative extraction; it just reduces noise
    before downstream parsing.
    """

    for selector in IGNORE_ELEMENTS:
        for node in soup.select(selector):
            node.decompose()


def path_to_page_url(path: Path, base_url: str) -> str:
    """Map a RAW_DIR local path to a canonical docs URL.

    Example:
        RAW_DIR/library/collections.html -> https://docs.python.org/3/library/collections.html

    If the path is not under RAW_DIR, fall back to file:// URI.
    """

    try:
        rel = path.resolve().relative_to(RAW_DIR.resolve()).as_posix()
        # urljoin needs base to end with '/'
        return urljoin(base_url.rstrip("/") + "/", rel)
    except Exception:
        return path.resolve().as_uri()


def read_html_file(path: Path, *, base_url: str = "https://docs.python.org/3/") -> HtmlPage:
    """Read a local HTML file and return a normalized HtmlPage."""

    html = read_text(path)
    soup = make_soup(html)
    strip_noise(soup)
    return HtmlPage(
        source=str(path),
        page_url=path_to_page_url(path, base_url=base_url),
        title=doc_title(soup),
        soup=soup,
    )


def read_html_url(
    url: str,
    *,
    timeout: float = 20.0,
    user_agent: str = "MiniRAG",
) -> HtmlPage:
    """Fetch an URL and return a normalized HtmlPage.

    This is optional (stdlib-only via urllib). In most workflows you ingest from
    the local `data/raw` HTML dump.
    """

    req = Request(url, headers={"User-Agent": user_agent})
    with urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        # Best-effort charset detection from headers.
        charset = None
        get_charset = getattr(resp.headers, "get_content_charset", None)
        if callable(get_charset):
            charset = get_charset("utf-8")
        html = raw.decode(charset or "utf-8", errors="replace")

    soup = make_soup(html)
    strip_noise(soup)
    return HtmlPage(source=url, page_url=url, title=doc_title(soup), soup=soup)


def load_page(source: str | Path, *, base_url: str = "https://docs.python.org/3/") -> HtmlPage:
    """Convenience wrapper.

    - If `source` starts with http(s), treat as URL.
    - Otherwise treat as local path.
    """

    if isinstance(source, Path):
        return read_html_file(source, base_url=base_url)

    s = str(source)
    if s.startswith("http://") or s.startswith("https://"):
        return read_html_url(s)

    return read_html_file(Path(s), base_url=base_url)
    
