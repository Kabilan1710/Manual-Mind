# Auth module — lazy imports to avoid fastapi at module init time
# Import jwt functions directly; dependencies require fastapi at runtime
