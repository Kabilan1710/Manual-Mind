CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_users_id ON users (id);
CREATE INDEX IF NOT EXISTS ix_users_email ON users (email);

CREATE TABLE IF NOT EXISTS manuals (
    id SERIAL PRIMARY KEY,
    device_name VARCHAR(255) NOT NULL,
    brand VARCHAR(255),
    model VARCHAR(255),
    file_path VARCHAR(1024) NOT NULL,
    device_category VARCHAR(255),
    semantic_metadata JSONB,
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_manuals_id ON manuals (id);
CREATE INDEX IF NOT EXISTS ix_manuals_device_name ON manuals (device_name);
CREATE INDEX IF NOT EXISTS ix_manuals_brand ON manuals (brand);
CREATE INDEX IF NOT EXISTS ix_manuals_model ON manuals (model);
CREATE INDEX IF NOT EXISTS ix_manuals_device_category ON manuals (device_category);

CREATE TABLE IF NOT EXISTS chat_history (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    response TEXT NOT NULL,
    session_id VARCHAR(64),
    intent VARCHAR(100),
    retrieval_trace JSONB,
    citations JSONB,
    confidence_score DOUBLE PRECISION,
    hallucination_risk DOUBLE PRECISION,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_chat_history_id ON chat_history (id);
CREATE INDEX IF NOT EXISTS ix_chat_history_user_id ON chat_history (user_id);
CREATE INDEX IF NOT EXISTS ix_chat_history_session_id ON chat_history (session_id);
CREATE INDEX IF NOT EXISTS ix_chat_history_intent ON chat_history (intent);

CREATE TABLE IF NOT EXISTS conversation_sessions (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL UNIQUE,
    user_id INTEGER,
    device_name VARCHAR(255),
    device_type VARCHAR(255),
    summary VARCHAR(4000),
    memory_state JSONB,
    troubleshooting_state JSONB,
    last_confidence_score DOUBLE PRECISION,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_conversation_sessions_id ON conversation_sessions (id);
CREATE INDEX IF NOT EXISTS ix_conversation_sessions_session_id ON conversation_sessions (session_id);
CREATE INDEX IF NOT EXISTS ix_conversation_sessions_user_id ON conversation_sessions (user_id);
