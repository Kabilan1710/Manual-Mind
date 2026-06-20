# Architecture — ManualMind

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Browser Client                           │
│              (Single-page HTML/JS — no build required)           │
└─────────────────────┬───────────────────────────────────────────┘
                      │ HTTP / WebSocket
┌─────────────────────▼───────────────────────────────────────────┐
│                      Nginx (Port 80)                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  /auth|/chat|/upload|/health|/ws|/metrics → backend:8000 │   │
│  │  /  → Static HTML frontend                               │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                   FastAPI Backend (Port 8000)                     │
│                                                                   │
│  ┌─────────────┐  ┌──────────────────────────────────────────┐  │
│  │ Auth Layer  │  │           Middleware Stack                │  │
│  │  JWT HS256  │  │  CORS → RequestContext → RateLimit        │  │
│  │  bcrypt pwd │  └──────────────────────────────────────────┘  │
│  └─────────────┘                                                  │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                    API Routes                               │  │
│  │  /auth  /upload  /manuals  /chat  /streaming  /ws          │  │
│  └───────────────────────┬────────────────────────────────────┘  │
│                          │                                        │
│  ┌───────────────────────▼────────────────────────────────────┐  │
│  │              Ingestion Pipeline                             │  │
│  │  File → PDF Extract → OCR → Clean → SectionDetect          │  │
│  │       → SemanticChunk → MetadataEnrich → Embed → FAISS     │  │
│  └───────────────────────┬────────────────────────────────────┘  │
│                          │                                        │
│  ┌───────────────────────▼────────────────────────────────────┐  │
│  │              RAG / Chat Pipeline                            │  │
│  │  Query → QueryUnderstanding → Intent Classification         │  │
│  │       → Embed Query → FAISS Search → Rerank                 │  │
│  │       → GroundingEngine → CitationMapper                    │  │
│  │       → HallucinationGuard → ConfidenceScore               │  │
│  │       → PromptBuilder → LLM (OpenAI / Ollama)              │  │
│  │       → ConversationMemory (PostgreSQL)                     │  │
│  └───────────────────────┬────────────────────────────────────┘  │
│                          │                                        │
│  ┌───────────────────────▼────────────────────────────────────┐  │
│  │         Infrastructure Providers                            │  │
│  │  EmbeddingProvider (SentenceTransformers)                   │  │
│  │  VectorProvider (FAISS)                                     │  │
│  │  LLMProvider (OpenAI / Ollama)                             │  │
│  │  StorageProvider (Local filesystem)                         │  │
│  │  Database (SQLAlchemy + Alembic)                           │  │
│  └────────────────────────────────────────────────────────────┘  │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                  PostgreSQL (Port 5432)                           │
│  users │ manuals │ chat_history │ conversation_sessions           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Domain Structure

```
backend/app/
├── auth/                    ← JWT, password hashing, dependencies
├── api/routes/              ← FastAPI route handlers
├── domains/
│   ├── chat/                ← Conversation orchestration
│   │   ├── intent/          ← QueryUnderstandingEngine
│   │   ├── memory/          ← ConversationMemoryManager
│   │   ├── grounding/       ← GroundingEngine, CitationMapper
│   │   ├── confidence/      ← GroundingConfidenceEngine
│   │   └── orchestration/   ← ConversationalResponseOrchestrator
│   ├── ingestion/           ← PDF → chunks → embeddings
│   │   ├── chunking/        ← SemanticChunker
│   │   ├── structure/       ← SectionDetector
│   │   ├── metadata/        ← MetadataEnrichmentService
│   │   └── ocr/             ← OCR fallback (Tesseract)
│   ├── retrieval/           ← Vector search + reranking
│   │   ├── pipeline.py      ← RetrievalPipeline
│   │   └── reranker.py      ← Reranker
│   ├── vectorstore/         ← FAISS wrapper
│   │   └── providers/       ← FAISSVectorStoreProvider
│   ├── manuals/             ← Manual CRUD
│   ├── interactions/        ← Session, streaming, WebSocket, rate limit
│   └── system/              ← Health checks
├── infrastructure/
│   ├── config.py            ← Pydantic settings
│   ├── database/            ← SQLAlchemy session, init_db
│   ├── logging/             ← structlog
│   └── providers/           ← AI provider factory
├── models/                  ← SQLAlchemy ORM models
└── shared/
    ├── exceptions/          ← Application exceptions
    ├── middleware/          ← CORS, rate limit, request context
    └── utils/               ← Retry, timing helpers
```

---

## Data Flow: Chat Request

```
POST /chat { question, session_id, device_name }
  │
  ├─ Auth middleware → verify JWT
  ├─ RequestContext middleware → attach request_id
  │
  ├─ ConversationalResponseOrchestrator.respond()
  │   ├─ 1. QueryUnderstandingEngine.understand()    → intent, keywords
  │   ├─ 2. ConversationMemoryManager.inject_context() → last N turns
  │   ├─ 3. EmbeddingProvider.embed_text(question)  → [384 floats]
  │   ├─ 4. RetrievalPipeline.retrieve()             → top-k chunks
  │   ├─ 5. Reranker.rerank()                        → re-scored chunks
  │   ├─ 6. GroundingEngine.assemble()               → context + citations
  │   ├─ 7. HallucinationGuard.check()               → warnings list
  │   ├─ 8. GroundingConfidenceEngine.score()        → confidence float
  │   ├─ 9. PromptBuilder.build()                    → full LLM prompt
  │   └─ 10. LLMProvider.generate()                  → response text
  │
  ├─ ChatHistoryRepository.save()  → PostgreSQL
  └─ Return ChatResponse { response, citations, confidence, intent, session_id }
```

---

## Database Schema

```sql
users (id, name, email, password, created_at)
manuals (id, device_name, brand, model, file_path, device_category,
         semantic_metadata, indexed_chunk_count, uploaded_at)
chat_history (id, user_id, question, response, session_id, intent,
              retrieval_trace, citations, confidence_score,
              hallucination_risk, timestamp)
conversation_sessions (id, session_id, user_id, device_name,
                       device_type, summary, memory_state,
                       troubleshooting_state, last_confidence_score,
                       created_at, updated_at)
```
