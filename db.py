from __future__ import annotations

# db.py - all PostgreSQL work for Sage (api.py calls these functions)
import os
from pathlib import Path

from dotenv import load_dotenv
from psycopg import errors
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

# Load .env from the project folder, even if uvicorn is started from somewhere else.
load_dotenv(Path(__file__).resolve().parent / ".env")

TOKEN_DAYS = 7                 # how long a login stays valid

pool = ConnectionPool(
    os.environ["DATABASE_URL"],
    kwargs={"row_factory": dict_row},   # rows come back as dicts
    open=True,
)


# ---------- small helpers ----------

def fetch_one(sql, params=()):
    with pool.connection() as conn:
        return conn.execute(sql, params).fetchone()


def fetch_all(sql, params=()):
    with pool.connection() as conn:
        return conn.execute(sql, params).fetchall()


def execute(sql, params=()) -> int:
    """Run INSERT/UPDATE/DELETE and return how many rows it changed."""
    with pool.connection() as conn:
        return conn.execute(sql, params).rowcount


def check_connection() -> bool:
    try:
        fetch_one("SELECT 1")
        return True
    except Exception:
        return False


# ---------- users ----------

def create_user(name: str, email: str, password_hash: str, salt: str) -> int | None:
    """Return the new user_id, or None if the email is already taken."""
    try:
        row = fetch_one(
            "INSERT INTO users (full_name, email, password_hash, salt) "
            "VALUES (%s, %s, %s, %s) RETURNING user_id",
            (name, email, password_hash, salt),
        )
        return row["user_id"]
    except errors.UniqueViolation:
        return None


def get_user_by_email(email: str):
    return fetch_one(
        "SELECT user_id, full_name, email, password_hash, salt FROM users WHERE email = %s",
        (email,),
    )


# ---------- login tokens ----------

def create_token(user_id: int) -> str:
    import secrets
    token = secrets.token_urlsafe(32)              # 43 characters, fits VARCHAR(64)
    with pool.connection() as conn:
        conn.execute("DELETE FROM auth_tokens WHERE expires_at < now()")   # tidy old ones
        conn.execute(
            "INSERT INTO auth_tokens (token, user_id, expires_at) "
            "VALUES (%s, %s, now() + make_interval(days => %s))",
            (token, user_id, TOKEN_DAYS),
        )
    return token


def get_user_by_token(token: str):
    """Return the user for a token that exists and has not expired, else None."""
    return fetch_one(
        "SELECT u.user_id, u.full_name, u.email "
        "FROM auth_tokens t JOIN users u ON u.user_id = t.user_id "
        "WHERE t.token = %s AND t.expires_at > now()",
        (token,),
    )


def delete_token(token: str):
    execute("DELETE FROM auth_tokens WHERE token = %s", (token,))


# ---------- chats and messages ----------

def create_chat(chat_id, user_id: int, title: str):
    execute(
        "INSERT INTO chats (chat_id, user_id, title) VALUES (%s, %s, %s)",
        (chat_id, user_id, title[:100]),
    )


def list_chats(user_id: int, limit: int = 50):
    return fetch_all(
        "SELECT chat_id AS id, title, updated_at FROM chats "
        "WHERE user_id = %s ORDER BY updated_at DESC LIMIT %s",
        (user_id, limit),
    )


def get_chat(chat_id, user_id: int):
    """Only returns the chat if it belongs to this user."""
    return fetch_one(
        "SELECT chat_id, title FROM chats WHERE chat_id = %s AND user_id = %s",
        (chat_id, user_id),
    )


def get_messages(chat_id) -> list[dict]:
    # Only role and content: this list is passed straight to the model.
    return fetch_all(
        "SELECT role, content FROM messages WHERE chat_id = %s ORDER BY message_id",
        (chat_id,),
    )


def add_exchange(chat_id, user_text: str, answer: str):
    """Save the question and answer together, and bump the chat to the top of Recent."""
    with pool.connection() as conn:          # one transaction: both rows or neither
        conn.execute(
            "INSERT INTO messages (chat_id, role, content) "
            "VALUES (%s, 'user', %s), (%s, 'assistant', %s)",
            (chat_id, user_text, chat_id, answer),
        )
        conn.execute("UPDATE chats SET updated_at = now() WHERE chat_id = %s", (chat_id,))


def delete_chat(chat_id, user_id: int) -> bool:
    return execute(
        "DELETE FROM chats WHERE chat_id = %s AND user_id = %s", (chat_id, user_id)
    ) > 0