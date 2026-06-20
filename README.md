# ManualMind — AI Device Support Platform

> AI-powered device manual assistant: RAG pipeline, JWT auth, streaming chat, full web UI.

---

## Quick Start (Docker)

```bash
cd chatbot_prod
echo "OPENAI_API_KEY=sk-your-key" >> backend/.env
docker-compose up --build
# Open http://localhost:80
```

## Quick Start (Local Python)

```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
# Open http://localhost:8000
```

---

## Architecture

```
Browser → Nginx (80)
  ├── /auth|/chat|/upload|/health|/ws → FastAPI (8000)
  └── /  → Static HTML Frontend

FastAPI:
  Auth (JWT HS256) → Upload → Ingestion Pipeline
    (PDF→OCR→Chunk→Embed→FAISS)
  Chat → RAG Pipeline
    (Intent→Retrieve→Rerank→Ground→LLM→Cite)
  └── PostgreSQL (users, manuals, chat_history, sessions)
```

---

## Features

| Layer | What's built |
|-------|-------------|
| Auth | JWT register/login/refresh, bcrypt passwords |
| Ingestion | PDF/TXT/MD, OCR fallback, semantic chunking, metadata enrichment |
| Embeddings | Sentence Transformers all-MiniLM-L6-v2 |
| Vector Store | FAISS with hybrid search + reranking |
| RAG | Intent detection, grounding, citations, hallucination guard, confidence scoring |
| Chat | Multi-turn memory, streaming SSE, WebSocket |
| Frontend | Dashboard, Chat, KB browser, Upload, History, Settings |

---

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | No | Create account |
| POST | `/auth/login` | No | Login → JWT |
| POST | `/auth/refresh` | No | Refresh token |
| POST | `/upload/manual` | Yes | Upload PDF |
| GET | `/manuals` | Yes | List manuals |
| POST | `/chat` | Yes | RAG chat |
| GET | `/chat/history` | Yes | Session history |
| GET | `/streaming/chat` | Yes | SSE streaming |
| WS | `/ws/chat/{session_id}` | Yes | WebSocket chat |
| GET | `/health` | No | Server status |
| GET | `/metrics` | No | System metrics |

---

## Ollama (Free Local LLM)

```bash
ollama pull llama3.1
# Set in .env: LLM_PROVIDER=ollama
# Select "Ollama (Local)" in UI
```

---

## Production Checklist

- [ ] `SECRET_KEY`: run `openssl rand -hex 32`
- [ ] Set `CORS_ORIGINS` to your domain
- [ ] `ENVIRONMENT=production`, `DEBUG=false`
- [ ] Enable `RATE_LIMIT_ENABLED=true`
- [ ] Add HTTPS to nginx.conf
