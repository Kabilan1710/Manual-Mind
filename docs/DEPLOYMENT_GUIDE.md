# Deployment Guide

## Prerequisites

- Docker + Docker Compose
- OR: Python 3.11+, PostgreSQL 14+

---

## Method 1 — Docker (Recommended)

### Step 1: Configure Environment
```bash
cd chatbot_prod
# Edit backend/.env
nano backend/.env

# Required changes:
SECRET_KEY=<run: openssl rand -hex 32>
OPENAI_API_KEY=sk-your-key   # or use Ollama
```

### Step 2: Launch
```bash
docker-compose up --build -d
```

### Step 3: Verify
```bash
curl http://localhost:8000/health
# → {"status":"running","service":"ManualMind"}

curl http://localhost:80
# → HTML frontend
```

### Services Running:
| Service | Port | Description |
|---------|------|-------------|
| nginx | 80 | Frontend + reverse proxy |
| backend | 8000 | FastAPI API |
| postgres | 5432 | Database |

---

## Method 2 — Local Python

### Step 1: Install Dependencies
```bash
cd backend
pip install -r requirements.txt

# For OCR support (optional):
# Ubuntu: sudo apt install tesseract-ocr
# Mac:    brew install tesseract
```

### Step 2: Start PostgreSQL
```bash
# Using Docker just for DB:
docker run -d --name pg \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=device_manual_chatbot \
  -p 5432:5432 postgres:16-alpine
```

### Step 3: Run Migrations
```bash
cd backend
alembic upgrade head
```

### Step 4: Start Server
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 5: Open App
```
http://localhost:8000
```

---

## Environment Variables Reference

| Variable | Required | Default | Notes |
|----------|----------|---------|-------|
| `SECRET_KEY` | YES | (weak default) | Change in production |
| `DATABASE_URL` | YES | postgresql://... | PostgreSQL connection |
| `OPENAI_API_KEY` | If using OpenAI | — | Leave blank for Ollama |
| `LLM_PROVIDER` | No | openai | `openai` or `ollama` |
| `OLLAMA_HOST` | If using Ollama | http://localhost:11434 | |
| `OLLAMA_MODEL` | If using Ollama | llama3.1 | |
| `EMBEDDING_MODEL_NAME` | No | all-MiniLM-L6-v2 | SentenceTransformer |
| `CHUNK_SIZE` | No | 1000 | Chars per chunk |
| `MAX_UPLOAD_MB` | No | 100 | Upload limit |
| `RATE_LIMIT_ENABLED` | No | false | Enable for production |

---

## Troubleshooting

### "sentence-transformers slow on first start"
Normal — model downloads on first use (~90MB). Subsequent starts are instant.

### "FAISS index not found"
Expected on first run — index is created when you upload first manual.

### "alembic upgrade head fails"
Check DATABASE_URL is correct and PostgreSQL is running.

### "OpenAI 401 error"
Set OPENAI_API_KEY in .env, or switch to Ollama (LLM_PROVIDER=ollama).

### Port 80 in use
Change nginx port in docker-compose.yml:
```yaml
ports:
  - "3000:80"  # use port 3000 instead
```
