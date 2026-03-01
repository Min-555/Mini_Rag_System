# MiniRAG (Python stdlib)

This is a minimal RAG-style prototype for searching Python standard library docs.

## Quick start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Put docs under `data/raw` (`.html`).
   HTML is stripped to text with BeautifulSoup for better results.
