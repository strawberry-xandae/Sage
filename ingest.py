# ingest.py - reads docs/ and builds the search index (course guide baseline)
# Exam change 2 of 2: ".sql" added to TEXT.
# Before re-indexing, delete the chroma_db folder, then:   python ingest.py
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from common import collection, embed
from tabular import read_tabular

CHUNK_CHARS = 1000
OVERLAP = 150
BATCH = 32

TABULAR = {".csv", ".xlsx", ".xls"}
TEXT = {".pdf", ".md", ".txt", ".docx", ".sql"}


def read_docx(path: Path) -> str:
    doc = Document(path)
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join(parts)


def read_file(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".docx":
        return read_docx(path)
    if ext == ".pdf":
        return "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
    return path.read_text(encoding="utf-8", errors="ignore")


def chunk(text: str) -> list[str]:
    text = " ".join(text.split())  # collapse whitespace
    step = CHUNK_CHARS - OVERLAP
    pieces = (text[i : i + CHUNK_CHARS] for i in range(0, len(text), step))
    return [p for p in pieces if p.strip()]


def index_chunks(source: str, chunks: list[str]):
<<<<<<< HEAD
    # Embed everything first: if Ollama fails halfway, the old chunks are still intact.
    vectors: list[list[float]] = []
    for start in range(0, len(chunks), BATCH):
        vectors += embed(chunks[start : start + BATCH])
    # Then replace this source's old chunks, so a shortened file leaves no stale pieces.
    collection.delete(where={"source": source})
    if not chunks:
        print(f"  {source}: no text found (scanned PDF? run OCR first)")
        return
=======
>>>>>>> 8006e3b (Update baseline config and ingest extensions)
    for start in range(0, len(chunks), BATCH):
        batch = chunks[start : start + BATCH]
        collection.upsert(
            ids=[f"{source}:{start + i}" for i in range(len(batch))],
            documents=batch,
            embeddings=vectors[start : start + BATCH],
            metadatas=[{"source": source, "chunk": start + i} for i in range(len(batch))],
        )
<<<<<<< HEAD
    print(f"  {source}: {len(chunks)} chunks")


def remove_deleted_files(current_sources: set[str], failed_files: set[str]):
    """Drop chunks whose file is no longer in docs/ (but keep files that only failed to read)."""
    stored = {m["source"] for m in collection.get(include=["metadatas"])["metadatas"]}
    for source in stored - current_sources:
        if source.split("#")[0] in failed_files:      # e.g. book.xlsx#Sheet1 of a failed book.xlsx
            continue
        collection.delete(where={"source": source})
        print(f"  {source}: removed (file no longer in docs/)")


def main():
    DOCS_DIR.mkdir(exist_ok=True)
    print(f"Reading {DOCS_DIR}")
    seen: set[str] = set()
    failed: set[str] = set()
    for path in sorted(DOCS_DIR.rglob("*")):
        if not path.is_file() or path.name.startswith("~$"):   # skip folders and Office lock files
            continue
        ext = path.suffix.lower()
        # Relative path, so week1/notes.pdf and week2/notes.pdf don't overwrite each other.
        name = path.relative_to(DOCS_DIR).as_posix()
        try:
            if ext in TABULAR:
                for label, chunks in read_tabular(path, name):
                    seen.add(label)
                    index_chunks(label, chunks)
            elif ext in TEXT:
                seen.add(name)
                index_chunks(name, chunk(read_file(path)))
        except Exception as err:                      # one bad file shouldn't stop the rest
            failed.add(name)
            print(f"  {name}: skipped ({err})")
    remove_deleted_files(seen, failed)
=======
    print(f"{source}: {len(chunks)} chunks")


def main():
    for path in Path("docs").rglob("*"):
        ext = path.suffix.lower()
        if ext in TABULAR:
            for label, chunks in read_tabular(path):
                index_chunks(label, chunks)
        elif ext in TEXT:
            index_chunks(path.name, chunk(read_file(path)))
>>>>>>> 8006e3b (Update baseline config and ingest extensions)
    print(f"Index holds {collection.count()} chunks")


if __name__ == "__main__":
    main()
