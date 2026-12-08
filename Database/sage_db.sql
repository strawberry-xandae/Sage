-- Run this INSIDE sage_db (create the database first; see README step 4).

CREATE TABLE IF NOT EXISTS users (
    user_id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name     VARCHAR(80)  NOT NULL,
    email         VARCHAR(120) NOT NULL UNIQUE,
    password_hash CHAR(64)     NOT NULL,          -- PBKDF2-SHA256, hex
    salt          CHAR(32)     NOT NULL,          -- random per user, hex
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now(),
    CONSTRAINT users_email_lowercase CHECK (email = lower(email))
);

CREATE TABLE IF NOT EXISTS auth_tokens (
    token      VARCHAR(64) PRIMARY KEY,
    user_id    BIGINT      NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS chats (
    chat_id    UUID         PRIMARY KEY,
    user_id    BIGINT       NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    title      VARCHAR(100) NOT NULL,
    created_at TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS messages (
    message_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    chat_id    UUID        NOT NULL REFERENCES chats(chat_id) ON DELETE CASCADE,
    role       VARCHAR(10) NOT NULL CHECK (role IN ('user', 'assistant')),
    content    TEXT        NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- indexes ----------

CREATE INDEX IF NOT EXISTS idx_auth_tokens_user   ON auth_tokens (user_id);
CREATE INDEX IF NOT EXISTS idx_chats_user_updated ON chats (user_id, updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_messages_chat      ON messages (chat_id, message_id);

-- ---------- app login role (recommended) ----------
-- Sage connects as sage_app instead of the postgres superuser.
-- It can read and write these four tables, but cannot drop tables or touch other databases.
-- Change the password, then put the same one in your .env file.

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'sage_app') THEN
        CREATE ROLE sage_app LOGIN PASSWORD 'change_this_password';
    END IF;
END $$;

GRANT CONNECT ON DATABASE sage_db TO sage_app;
GRANT USAGE ON SCHEMA public TO sage_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON users, auth_tokens, chats, messages TO sage_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO sage_app;
