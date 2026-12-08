# common.py - shared settings and helpers (imported, never run)
import os
from pathlib import Path

import chromadb
import ollama

BASE_DIR = Path(__file__).resolve().parent      # the project folder, wherever it lives
DOCS_DIR = BASE_DIR / "docs"                    # put your PDF, DOCX, CSV, XLSX files here
DB_DIR = BASE_DIR / "chroma_db"                 # the search index (created automatically)

# Change the model without editing code:  setx SAGE_CHAT_MODEL "llama3.1:8b"
CHAT_MODEL = os.getenv("SAGE_CHAT_MODEL", "gpt-oss:20b")
EMBED_MODEL = os.getenv("SAGE_EMBED_MODEL", "nomic-embed-text")
NUM_CTX = 8192          # Ollama's default context is small; raise it so retrieved chunks fit

# Chunks farther than this (cosine distance, 0 = identical) are treated as "not relevant",
# so Sage says she doesn't know instead of answering from a weak match.
# Tune it with test questions: raise it if good passages get dropped, lower it if junk gets through.
MAX_DISTANCE = 0.7

_client = chromadb.PersistentClient(path=str(DB_DIR))
collection = _client.get_or_create_collection("docs", metadata={"hnsw:space": "cosine"})


def embed(texts: list[str]) -> list[list[float]]:
    """Turn texts into vectors with the embedding model (one vector per text)."""
    return ollama.embed(model=EMBED_MODEL, input=texts)["embeddings"]


def retrieve(query: str, k: int = 4) -> list[dict]:
    """Return the k closest chunks that pass MAX_DISTANCE, nearest first."""
    total = collection.count()
    if total == 0:
        return []
    res = collection.query(query_embeddings=embed([query]), n_results=min(k, total))
    hits = [
        {"text": doc, "source": meta["source"], "chunk": meta["chunk"], "distance": dist}
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]
    return [h for h in hits if h["distance"] <= MAX_DISTANCE]