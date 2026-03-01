from __future__ import annotations
from pathlib import Path
from bs4 import BeautifulSoup, FeatureNotFound
from src.config import RAW_DIR


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def _make_soup(html: str) -> BeautifulSoup:
    try:
        return BeautifulSoup(html, "lxml")
    except FeatureNotFound:
        return BeautifulSoup(html, "html.parser")


def _doc_title(soup: BeautifulSoup) -> str:
    h1 = soup.find("h1")
    if h1:
        return h1.get_text(" ", strip=True)
    title = soup.find("title")
    return title.get_text(" ", strip=True) if title else ""


def _summarize_dl(dl) -> dict:
    dt = dl.find("dt")
    dd = dl.find("dd")
    sig = dt.get_text(" ", strip=True) if dt else ""
    desc = dd.get_text(" ", strip=True) if dd else ""
    if len(desc) > 240:
        desc = desc[:240] + "..."
    return {"signature": sig, "desc": desc}


def analyze_html(path: Path, max_items: int = 3) -> dict:
    soup = _make_soup(_read_text(path))

    functions = soup.select("dl.py.function")
    classes = soup.select("dl.py.class")
    methods = soup.select("dl.py.method")
    attributes = soup.select("dl.py.attribute")
    data = soup.select("dl.py.data")

    sample_items = []
    for dl in (functions[:max_items] + classes[:max_items] + methods[:max_items]):
        sample_items.append(_summarize_dl(dl))

    return {
        "file": str(path.relative_to(RAW_DIR)),
        "title": _doc_title(soup),
        "counts": {
            "function": len(functions),
            "class": len(classes),
            "method": len(methods),
            "attribute": len(attributes),
            "data": len(data),
            "py_total": len(soup.select("dl.py")),
        },
        "sample_items": sample_items,
    }


def pick_representative_files(library_dir: Path, limit: int = 7) -> list[Path]:
    preferred = [
        "collections.html",
        "logging.html",
        "asyncio-task.html",
        "stdtypes.html",
        "intro.html",
        "language.html",
        "zlib.html"
    ]

    picked: list[Path] = []
    for name in preferred:
        p = library_dir / name
        if p.exists():
            picked.append(p)

    if len(picked) >= limit:
        return picked[:limit]

    for p in sorted(library_dir.glob("*.html")):
        if p not in picked:
            picked.append(p)
        if len(picked) >= limit:
            break

    return picked


from src.rag.ingestion.extract_symbols import extract_symbols_from_soup
def test_extract_symbols() -> None:
    path = RAW_DIR / "library" / "collections.html"
    soup = _make_soup(_read_text(path))

    symbols = extract_symbols_from_soup(soup, path)

    print(len(symbols))

def main() -> None:
    library_dir = RAW_DIR / "library"
    if not library_dir.exists():
        raise SystemExit(f"RAW library dir not found: {library_dir}")

    files = pick_representative_files(library_dir)
    print(f"RAW_DIR={RAW_DIR}")
    print(f"Analyzing {len(files)} representative HTML files under {library_dir}...")

    for path in files:
        info = analyze_html(path)
        c = info["counts"]
        print("---")
        print(info["file"])
        if info["title"]:
            print(f"title: {info['title']}")
        print(
            "counts: "
            f"function={c['function']} class={c['class']} method={c['method']} "
            f"attribute={c['attribute']} data={c['data']} py_total={c['py_total']}"
        )
        for i, item in enumerate(info["sample_items"], start=1):
            if item["signature"]:
                print(f"  [{i}] {item['signature']}")
            if item["desc"]:
                print(f"      {item['desc']}")


if __name__ == "__main__":
    # main()
    test_extract_symbols()

