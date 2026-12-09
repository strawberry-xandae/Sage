from __future__ import annotations

# api.py - Sage backend
# Wraps answer_strictly (agent.py) behind a web API, with login / sign up, saved chats
# for the "Recent" sidebar, and Temporary chats that are never stored.
# All database work lives in db.py (PostgreSQL); this file only handles requests.
#
# Run:   uvicorn api:app --port 8000
# Open:  http://localhost:8000   (serves frontend\index.html, styles.css, app.js)

import hashlib
import hmac
import secrets
import uuid
from pathlib import Path

import ollama
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import db
<<<<<<< HEAD
from agent import DONT_KNOW, SYSTEM, answer_strictly
from common import BASE_DIR, CHAT_MODEL, collection
=======
from agent import SYSTEM, run_agent
from common import CHAT_MODEL, collection
>>>>>>> 8006e3b (Update baseline config and ingest extensions)

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
HISTORY_MESSAGES = 20          # how many past messages the model sees

<<<<<<< HEAD
SAGE_SYSTEM = (
    "You are Sage, a careful document assistant. "
    + SYSTEM
    + " Never use outside knowledge for facts, names, numbers or dates. "
    f"If the retrieved passages do not clearly answer the question, reply exactly: \"{DONT_KNOW}\""
)
=======
# Exam baseline: the system prompt is used exactly as in agent.py (no additions).
SAGE_SYSTEM = SYSTEM
>>>>>>> 8006e3b (Update baseline config and ingest extensions)

NO_DOCS_ANSWER = (
    "I don't have any documents to read yet, so I can't answer that. "
    "Add files to the docs folder and run ingest.py, then ask me again."
)


def hash_password(password: str, salt_hex: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), 200_000
    ).hex()


def parse_chat_id(chat_id: str) -> uuid.UUID:
    try:
        return uuid.UUID(chat_id)
    except ValueError:
        raise HTTPException(404, "Chat not found.")


# ---------- request bodies ----------

class SignupIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: str = Field(min_length=3, max_length=120)
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: str
    password: str


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    chat_id: str | None = None   # omit to start a new chat
    temporary: bool = False      # Temporary chat: answered but never saved


# ---------- app ----------

app = FastAPI(title="Sage API")

# Only needed if you open the frontend from another port (e.g. VS Code Live Server).
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500", "http://127.0.0.1:5500",
        "http://localhost:5173", "http://127.0.0.1:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary chats live in memory only: {(user_id, chat_id): [messages]}
temp_chats: dict[tuple[int, str], list[dict]] = {}


def current_user(authorization: str = Header(default="")) -> dict:
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(401, "Please log in.")
    user = db.get_user_by_token(token)
    if not user:
        raise HTTPException(401, "Your session expired. Please log in again.")
    return {**user, "token": token}


# ---------- auth ----------

@app.post("/api/signup")
def signup(body: SignupIn):
    name, email = body.name.strip(), body.email.strip().lower()
    salt = secrets.token_hex(16)
    user_id = db.create_user(name, email, hash_password(body.password, salt), salt)
    if user_id is None:
        raise HTTPException(409, "An account with that email already exists.")
    return {"token": db.create_token(user_id), "user": {"name": name, "email": email}}


@app.post("/api/login")
def login(body: LoginIn):
    user = db.get_user_by_email(body.email.strip().lower())
    if not user or not hmac.compare_digest(
        user["password_hash"], hash_password(body.password, user["salt"])
    ):
        raise HTTPException(401, "Wrong email or password.")
    return {
        "token": db.create_token(user["user_id"]),
        "user": {"name": user["full_name"], "email": user["email"]},
    }


@app.post("/api/logout")
def logout(user: dict = Depends(current_user)):
    db.delete_token(user["token"])
    return {"ok": True}


@app.get("/api/me")
def me(user: dict = Depends(current_user)):
    return {"name": user["full_name"], "email": user["email"]}


# ---------- status ----------

@app.get("/api/health")
def health():
    try:
        ollama.show(CHAT_MODEL)
        model_ok = True
    except Exception:
        model_ok = False
    return {
        "model": CHAT_MODEL,
        "model_ready": model_ok,
        "database_ready": db.check_connection(),
        "chunks_indexed": collection.count(),
    }


# ---------- chats (Recent sidebar) ----------

@app.get("/api/chats")
def list_chats(user: dict = Depends(current_user)):
    return db.list_chats(user["user_id"])


@app.get("/api/chats/{chat_id}")
def get_chat(chat_id: str, user: dict = Depends(current_user)):
    cid = parse_chat_id(chat_id)
    chat_row = db.get_chat(cid, user["user_id"])
    if not chat_row:
        raise HTTPException(404, "Chat not found.")
    return {"id": cid, "title": chat_row["title"], "messages": db.get_messages(cid)}


@app.delete("/api/chats/{chat_id}")
def delete_chat(chat_id: str, user: dict = Depends(current_user)):
    if not db.delete_chat(parse_chat_id(chat_id), user["user_id"]):
        raise HTTPException(404, "Chat not found.")
    return {"ok": True}


# ---------- asking Sage ----------

@app.post("/api/chat")
def chat(body: ChatIn, user: dict = Depends(current_user)):
    text = body.message.strip()
    user_id = user["user_id"]
    title = text[:40] + ("…" if len(text) > 40 else "")

    # 1. Load this chat's earlier messages.
    if body.temporary:
        chat_id = body.chat_id or str(uuid.uuid4())
        past = temp_chats.setdefault((user_id, chat_id), [])
    elif body.chat_id:
        cid = parse_chat_id(body.chat_id)
        chat_row = db.get_chat(cid, user_id)
        if not chat_row:
            raise HTTPException(404, "Chat not found.")
        title, past = chat_row["title"], db.get_messages(cid)
    else:
        cid = uuid.uuid4()          # the row is created in step 3, only once we have an answer
        past = []

    # 2. Ask the agent (or refuse when nothing is indexed yet).
    if collection.count() == 0:
        answer = NO_DOCS_ANSWER
    else:
        history = (
            [{"role": "system", "content": SAGE_SYSTEM}]
            + past[-HISTORY_MESSAGES:]
            + [{"role": "user", "content": text}]
        )
        try:
            answer = answer_strictly(history)
        except Exception as err:  # Ollama not running, model missing, etc.
            raise HTTPException(503, f"Sage can't reach her model right now: {err}")

    # 3. Save the exchange (Temporary chats stay in memory only).
    if body.temporary:
        past += [{"role": "user", "content": text}, {"role": "assistant", "content": answer}]
    else:
        if not body.chat_id:
            db.create_chat(cid, user_id, title)
        db.add_exchange(cid, text, answer)
        chat_id = str(cid)

    return {"chat_id": chat_id, "title": title, "temporary": body.temporary, "answer": answer}


# ---------- frontend ----------
# Mounted last so the /api routes above take priority.
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
