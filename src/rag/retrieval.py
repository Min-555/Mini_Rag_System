from pathlib import Path
import json
from typing import Dict, List

from src.rag.text import tokenize


def _load_index(index_file: Path) -> List[Dict[str, object]]:
    if not index_file.exists():
        raise FileNotFoundError(f"Index file not found: {index_file}")

    data = json.loads(index_file.read_text(encoding="utf-8"))
    chunks = data.get("chunks")
    if not isinstance(chunks, list):
        raise ValueError("Index file is invalid or missing 'chunks'.")
    return chunks


def search(query: str, index_file: Path, top_k: int = 5) -> List[Dict[str, object]]:
    query = query.strip()
    if not query:
        raise ValueError("Query must not be empty.")
    if top_k < 1:
        raise ValueError("top_k must be >= 1.")

    chunks = _load_index(index_file)
    terms = set(tokenize(query))
    if not terms:
        raise ValueError("Query must contain at least one alphanumeric token.")

    results: List[Dict[str, object]] = []
    for chunk in chunks:
        tokens = chunk.get("tokens")
        if not isinstance(tokens, dict):
            raise ValueError("Index contains an invalid token map.")

        score = sum(int(tokens.get(term, 0)) for term in terms)
        if score <= 0:
            continue

        results.append(
            {
                "source": chunk.get("source"),
                "text": chunk.get("text"),
                "score": score,
            }
        )

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:top_k]
