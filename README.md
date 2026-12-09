# Sage

Sage is a local Retrieval-Augmented Generation (RAG) document assistant built with **FastAPI**, **Ollama**, **ChromaDB**, and **PostgreSQL**. Users can sign up, log in, and ask questions grounded strictly in uploaded course/reference documents (`.pdf`, `.docx`, `.txt`, `.md`, `.csv`, `.xlsx`, `.xls`) with source citations (`[file:chunk]`).

---

## Overview & Architecture

- **Frontend (`frontend/`)**: Vanilla HTML, CSS, and JavaScript single-page interface supporting user authentication, saved conversation history ("Recent" sidebar), and Temporary chats.
- **Backend API (`api.py`)**: FastAPI REST server handling PBKDF2-SHA256 user authentication, Bearer token sessions, chat persistence, and health checks.
- **RAG Agent (`agent.py` & `common.py`)**: Tool-calling Ollama agent (`search_docs`) that retrieves relevant document chunks from ChromaDB using cosine similarity (`MAX_DISTANCE = 0.7`) and refuses to answer when no supporting context is found.
- **Document Ingestion (`ingest.py` & `tabular.py`)**: Reads files from `docs/`, chunks prose (1,000 characters with 150-character overlap) and tabular sheets (10 rows per chunk), generates embeddings via Ollama, and stores them in `chroma_db/`.
- **Database (`db.py` & `Database/sage_db.sql`)**: PostgreSQL database storing `users`, `auth_tokens`, `chats`, and `messages` using a least-privilege `sage_app` role.

---

## Prerequisites

Make sure the following are installed on your machine before setting up the project:

1. **Python 3.9+** (Python 3.10+ recommended; Python 3.9 requires `eval_type_backport`)
2. **PostgreSQL** (running locally on port `5432`)
3. **Ollama** (installed and running locally)
4. **Hardware Recommendation**: At least **8 GB–16 GB RAM** when running `llama3.1:8b` locally (or use a lighter 3B model such as `llama3.2:3b` on 8 GB systems).

---

## Setup & Installation Guide

### 1. Clone the Repository
```bash
git clone https://github.com/strawberry-xandae/Sage.git
cd Sage
```

### 2. Create a Virtual Environment & Install Dependencies
Windows (PowerShell):
```
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
macOS / Linux:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Pull the Required Ollama Models
Pull the embedding model and chat model in your terminal:
```
ollama pull nomic-embed-text
ollama pull llama3.1:8b
```
(Optional: On lower-RAM laptops, pull llama3.2:3b instead and edit CHAT_MODEL in common.py. Not allowed in the exam.)

### 4. Set Up the PostgreSQL Database
1. Open `Database/sage_db.sql` and replace `'change_this_password'` with your own password.

2. Create the database, then run the script **inside** it (otherwise the tables end up in the `postgres` database):
```
psql -U postgres -c "CREATE DATABASE sage_db;"
psql -U postgres -d sage_db -f Database/sage_db.sql
```
In pgAdmin: right-click Databases → Create → Database… named `sage_db`, then open the Query Tool **on sage_db** and run the script.

### 5. Configure Environment Variables
1. Copy .env.example to .env:
```
Copy-Item .env.example .env
```

2. Update .env with your sage_app password and preferred Ollama chat model:
```
DATABASE_URL=postgresql://sage_app:your_password_here@localhost:5432/sage_db
```

### 6. Build the Vector Index from Included Documents
1. Run the ingestion script to populate chroma_db/:
```
python ingest.py
```
(Re-run python ingest.py whenever you add, update, or delete files in docs/.)

## Running the Application
Start the backend; it also serves the frontend:
```
.\.venv\Scripts\Activate.ps1
uvicorn api:app --port 8000
```
Then open http://localhost:8000, create an account (minimum 8-character password), and start asking questions about your indexed documents.
<<<<<<< HEAD

The chat model comes from `SAGE_CHAT_MODEL` in `.env`. If you change `common.py`'s embedding settings or the embedding model, delete `chroma_db/` and run `python ingest.py` again.

Optional: to work on the frontend with a separate static server, run `py -m http.server 5173` inside `frontend/` and open http://localhost:5173 (the backend must still be running).
=======

If you change the embedding model, delete `chroma_db/` and run `python ingest.py` again.

Optional: to work on the frontend with a separate static server, run `py -m http.server 5173` inside `frontend/` and open http://localhost:5173 (the backend must still be running).

---

## COMP 018 Final Exam mode (baseline)

The RAG files (`common.py`, `agent.py`, `rag.py`, `ingest.py`, `tabular.py`) match the course guide exactly, with only the two changes the exam allows:

1. `common.py`: `CHAT_MODEL = "llama3.1:8b"`
2. `ingest.py`: `TEXT = {".pdf", ".md", ".txt", ".docx", ".sql"}`

Baseline settings: 1,000-char chunks / 150 overlap, 10 rows per CSV/Excel chunk, top-k 4, cosine, `NUM_CTX = 8192`, temperature 0.2, `MAX_STEPS = 5`, system prompt unchanged. The login/chat web app (`api.py`, `db.py`, `frontend/`) only wraps `run_agent` and is not part of the graded agent.

Before the exam:

```
ollama pull llama3.1:8b
ollama pull nomic-embed-text
python check_corpus.py        # prefixes + secret scan of docs/
rmdir /s /q chroma_db         # delete the old index (PowerShell: Remove-Item -Recurse -Force chroma_db)
python ingest.py              # every file must show more than 0 chunks
python agent.py               # test in the terminal
```

docs/ prefixes: `REF_`, `A2_`, `A3_`, `A4_G05_` ..., `MT_`, `FB_`, `EX_`. Never put a real `.env`, passwords, hashes or keys in docs/.
>>>>>>> 8006e3b (Update baseline config and ingest extensions)
