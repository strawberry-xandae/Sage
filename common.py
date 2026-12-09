# common.py - shared settings and helpers (imported, never run)
# COMP 018 final exam baseline: identical to the course guide except for CHAT_MODEL.
import chromadb
import ollama
from dotenv import load_dotenv

CHAT_MODEL = "llama3.1:8b"          # exam change 1 of 2
EMBED_MODEL = "nomic-embed-text"
NUM_CTX = 8192  # Ollama's default context is small; raise it so retrieved chunks fit

<<<<<<< HEAD
# Read .env here so every script (ingest.py, rag.py, agent.py, api.py) uses the same settings.
load_dotenv(BASE_DIR / ".env")

CHAT_MODEL = os.getenv("SAGE_CHAT_MODEL", "llama3.1:8b")
EMBED_MODEL = os.getenv("SAGE_EMBED_MODEL", "nomic-embed-text")
NUM_CTX = 8192          # Ollama's default context is small; raise it so retrieved chunks fit

# Chunks farther than this (cosine distance, 0 = identical) are treated as "not relevant",
# so Sage says she doesn't know instead of answering from a weak match.
# Tune it with test questions: raise it if good passages get dropped, lower it if junk gets through.
# Set SAGE_MAX_DISTANCE in .env to change it without editing code.
MAX_DISTANCE = float(os.getenv("SAGE_MAX_DISTANCE", "0.7"))

_client = chromadb.PersistentClient(path=str(DB_DIR))
collection = _client.get_or_create_collection("docs", metadata={"hnsw:space": "cosine"})


def embed(texts: list[str], kind: str = "document") -> list[list[float]]:
    """Turn texts into vectors (one per text).

    kind is "document" when indexing and "query" for questions. nomic-embed-text was trained
    with these task prefixes, and search is noticeably better with them.
    After changing this, delete chroma_db and run ingest.py again.
    """
    prefix = ""
    if "nomic" in EMBED_MODEL:
        prefix = "search_query: " if kind == "query" else "search_document: "
    return ollama.embed(model=EMBED_MODEL, input=[prefix + t for t in texts])["embeddings"]


def retrieve(query: str, k: int = 4) -> list[dict]:
    """Return the k closest chunks that pass MAX_DISTANCE, nearest first."""
    total = collection.count()
    if total == 0:
        return []
    res = collection.query(query_embeddings=embed([query], kind="query"), n_results=min(k, total))
    hits = [
=======
_client = chromadb.PersistentClient(path="./chroma_db")
collection = _client.get_or_create_collection(
    "docs", metadata={"hnsw:space": "cosine"}
)


def embed(texts: list[str]) -> list[list[float]]:
    return ollama.embed(model=EMBED_MODEL, input=texts)["embeddings"]


def retrieve(query: str, k: int = 4) -> list[dict]:
    res = collection.query(query_embeddings=embed([query]), n_results=k)
    return [
>>>>>>> 8006e3b (Update baseline config and ingest extensions)
        {"text": doc, "source": meta["source"], "chunk": meta["chunk"], "distance": dist}
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]
<<<<<<< HEAD
    return [h for h in hits if h["distance"] <= MAX_DISTANCE]
=======
>>>>>>> 8006e3b (Update baseline config and ingest extensions)
