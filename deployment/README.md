# Deployment

Phase 1 includes a Docker-ready local stack in the repository root:

```bash
docker compose up --build
```

The compose stack contains the backend API and PostgreSQL only. Ollama can run separately on the host and is reached through `OLLAMA_HOST`.

