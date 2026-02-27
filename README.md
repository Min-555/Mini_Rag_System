# MiniRAG (Python stdlib)

This is a minimal RAG-style prototype for searching Python standard library docs.

## Quick start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Put docs under `data/raw` (e.g., `.txt`, `.md`, `.rst`, `.html`).
   HTML is stripped to text with BeautifulSoup for better results.
3. Start the server:
   ```bash
   python main.py
   ```
4. Open <http://localhost:8000> and click **Rebuild index**.

## API

- `POST /ingest` — rebuilds the index from `data/raw`.
- `POST /query` — searches the index (JSON body: `{ "query": "...", "top_k": 5 }`).
