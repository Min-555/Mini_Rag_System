"""
RESULTS:
    TOTAL: 9071
    ('method', 2920)
    ('function', 2177)
    ('data', 1469)
    ('attribute', 1284)
    ('class', 911)
    ('exception', 310)
"""

from pathlib import Path
from bs4 import BeautifulSoup, FeatureNotFound
from collections import Counter
from src.config import RAW_DIR
from src.rag.ingestion.test.test_parse import _make_soup, _read_text
from src.rag.ingestion.selectors import MAIN_CONTAINER

def find_dl_type(path:Path) -> Counter:
    soup = _make_soup(_read_text(path)) 

    root = soup.select_one(MAIN_CONTAINER) or soup
    
    dl_type_count = Counter()

    for dl in root.select("dl.py"):
        classes = dl.get("class", [])
        for c in classes:
            if c!= "py":
                dl_type_count[c] += 1

    return dl_type_count

def main() -> None:
    library_dir = RAW_DIR / "library"
    if not library_dir.exists():
        raise SystemExit(f"RAW library dir not found: {library_dir}")

    files = set(library_dir.glob("*.html"))

    all_dl_count = Counter()
    for file in files:
        dl = find_dl_type(file)
        all_dl_count += dl

    print("TOTAL:", sum(all_dl_count.values()))
    for k in all_dl_count.most_common():
        print(k)

if __name__ == "__main__":
    main()