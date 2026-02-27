from collections import Counter
from bs4 import BeautifulSoup
from pathlib import Path
import json
from typing import Dict, List

from src.rag.chunking import chunk_text
from src.rag.text import tokenize


def _iter_doc_files(raw_dir: Path) -> List[Path]:
    patterns = ("*.txt", "*.md", "*.rst", "*.html", "*.htm")
    files: List[Path] = []
    for pattern in patterns:
        files.extend(raw_dir.rglob(pattern))
    return sorted(set(files))


def _read_document(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".html", ".htm"}:
        soup = BeautifulSoup(text, "html.parser")
        for tag in soup(["script", "style", "nav", "header", "footer"]):
            tag.decompose()
        return soup.get_text(" ", strip=True)
    return text


def build_index(
    raw_dir: Path, index_file: Path, chunk_size: int = 500, overlap: int = 50
) -> int:
    if not raw_dir.exists():
        raise FileNotFoundError(f"Raw docs directory not found: {raw_dir}")

    index: List[Dict[str, object]] = []
    for path in _iter_doc_files(raw_dir):
        text = _read_document(path)
        for i, chunk in enumerate(chunk_text(text, chunk_size, overlap)):
            tokens = tokenize(chunk)
            if not tokens:
                continue
            counts = Counter(tokens)
            index.append(
                {
                    "id": f"{path.name}-{i}",
                    "source": str(path.relative_to(raw_dir)),
                    "text": chunk,
                    "tokens": dict(counts),
                    "length": sum(counts.values()),
                }
            )

    index_file.parent.mkdir(parents=True, exist_ok=True)
    payload = {"chunks": index}
    index_file.write_text(json.dumps(payload, ensure_ascii=True, indent=2))
    return len(index)
