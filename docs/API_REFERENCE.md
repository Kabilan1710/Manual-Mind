# API Reference

Base URL: `http://localhost:8000`

All protected endpoints require: `Authorization: Bearer <access_token>`

---

## Auth

### POST /auth/register
```json
Request:  { "name": "string", "email": "string", "password": "string (min 8)" }
Response: { "access_token": "...", "refresh_token": "...", "user_id": 1, "name": "...", "email": "..." }
Errors:   409 — email already registered
```

### POST /auth/login
```json
Request:  { "email": "string", "password": "string" }
Response: { "access_token": "...", "refresh_token": "...", "user_id": 1, "name": "...", "email": "..." }
Errors:   401 — invalid credentials
```

### POST /auth/refresh
```json
Request:  { "refresh_token": "string" }
Response: { "access_token": "...", "refresh_token": "...", ... }
Errors:   401 — invalid or expired token
```

---

## Upload

### POST /upload/manual  🔒
```
Content-Type: multipart/form-data
Fields:
  file         — PDF/TXT/MD file (required)
  device_name  — string (required)
  brand        — string (optional)
  model        — string (optional)

Response 201:
{
  "id": 1,
  "device_name": "Samsung AC",
  "brand": "Samsung",
  "model": "AR09BVHG",
  "file_path": "/app/manuals-storage/raw/1_manual.pdf",
  "filename": "manual.pdf",
  "indexed_chunk_count": 142,
  "uploaded_at": "2026-06-07T10:00:00Z"
}
```

---

## Manuals

### GET /manuals  🔒
```json
Response: [{ "id": 1, "device_name": "...", "brand": "...", "model": "...",
             "device_category": "...", "indexed_chunk_count": 142,
             "semantic_metadata": {...}, "uploaded_at": "..." }]
```

### GET /manuals/{id}  🔒
```json
Response: { ...same as above, single object }
Errors:   404 — manual not found
```

---

## Chat

### POST /chat  🔒
```json
Request:
{
  "question": "What does E4 error mean?",
  "session_id": "optional-uuid",
  "device_name": "Samsung AC",    // optional — filters to this device
  "top_k": 5,                     // optional — chunks to retrieve (default: 5)
  "provider": "ollama"            // optional — override LLM provider
}

Response:
{
  "session_id": "uuid",
  "question": "What does E4 error mean?",
  "response": "## Troubleshooting: Error E4\n\n...",
  "intent": "error_code",
  "citations": [
    { "citation_id": "C1", "source": "Samsung AC - troubleshooting",
      "text_snippet": "E4 indicates...", "relevance_score": 0.89 }
  ],
  "confidence": {
    "answer_confidence": 0.82,
    "hallucination_risk": 0.18
  },
  "source_chunks": [
    { "text": "E4 means...", "score": 0.89, "metadata": {...} }
  ],
  "troubleshooting": { "active": true, "problem_type": "error_code" },
  "warnings": [],
  "timestamp": "2026-06-07T10:00:00Z"
}
```

### GET /chat/history  🔒
```
Query params: session_id=<uuid>
Response: [{ "id": 1, "question": "...", "response": "...", "intent": "...",
             "confidence_score": 0.82, "timestamp": "..." }]
```

### GET /streaming/chat  🔒
```
Query params: question=... session_id=... device_name=...
Response: text/event-stream
  data: {"token": "E4", "is_final": false}
  data: {"token": " means", "is_final": false}
  data: {"token": "", "is_final": true, "session_id": "..."}
```

### WS /ws/chat/{session_id}  🔒
```
Connect: ws://localhost:8000/ws/chat/<session_id>
Send:    { "type": "chat", "question": "...", "device_name": "..." }
Receive: { "type": "token", "data": "E4 means..." }
         { "type": "complete", "data": { ...full ChatResponse } }
```

---

## System

### GET /health
```json
{ "status": "running", "service": "ManualMind", "version": "1.0.0" }
```

### GET /health/database
```json
{ "status": "ok", "database": "postgresql" }
```

### GET /health/vectorstore
```json
{ "status": "ok", "indexed_chunks": 1842 }
```

### GET /metrics
```json
{
  "service": "ManualMind",
  "environment": "development",
  "metrics": {
    "manuals_indexed": 5,
    "total_chunks": 1842,
    "chat_messages": 47,
    "embedding_dim": 384,
    "chunk_size": 1000
  }
}
```
