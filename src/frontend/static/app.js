const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");

function setStatus(message, isError = false) {
  statusEl.textContent = message;
  statusEl.className = isError ? "status error" : "status";
}

function clearResults() {
  resultsEl.innerHTML = "";
}

function renderResults(results) {
  clearResults();
  if (!results.length) {
    resultsEl.innerHTML = "<li>No results yet.</li>";
    return;
  }
  results.forEach((result) => {
    const item = document.createElement("li");
    item.innerHTML = `
      <div class="result-header">
        <span class="source">${result.source || "unknown"}</span>
        <span class="score">score: ${result.score}</span>
      </div>
      <pre>${result.text}</pre>
    `;
    resultsEl.appendChild(item);
  });
}

async function postJSON(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const payload = await response.json();
  if (!response.ok) {
    const message = payload.detail || "Request failed";
    throw new Error(message);
  }
  return payload;
}

document.getElementById("search").addEventListener("click", async () => {
  const query = document.getElementById("query").value.trim();
  if (!query) {
    setStatus("Enter a question to search.", true);
    return;
  }

  setStatus("Searching...");
  try {
    const payload = await postJSON("/query", { query, top_k: 5 });
    renderResults(payload.results || []);
    setStatus("Search complete.");
  } catch (error) {
    setStatus(error.message, true);
  }
});

document.getElementById("reindex").addEventListener("click", async () => {
  setStatus("Rebuilding index...");
  try {
    const payload = await postJSON("/ingest", { chunk_size: 500, overlap: 50 });
    setStatus(`Indexed ${payload.chunks_indexed} chunks.`);
  } catch (error) {
    setStatus(error.message, true);
  }
});
