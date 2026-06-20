from pathlib import Path


def test_phase_one_structure_exists():
    root = Path(__file__).resolve().parents[1]
    expected = [
        root / "backend" / "app" / "main.py",
        root / "backend" / "app" / "domains" / "ingestion" / "orchestrator.py",
        root / "backend" / "app" / "domains" / "ingestion" / "structure" / "document_structure_analyzer.py",
        root / "backend" / "app" / "domains" / "ingestion" / "chunking" / "semantic_chunker.py",
        root / "backend" / "app" / "domains" / "ingestion" / "metadata" / "metadata_enrichment_service.py",
        root / "backend" / "app" / "domains" / "ingestion" / "ocr" / "ocr_pipeline.py",
        root / "backend" / "app" / "domains" / "ingestion" / "tables" / "table_parser.py",
        root / "backend" / "app" / "domains" / "retrieval" / "hybrid_retriever.py",
        root / "backend" / "app" / "domains" / "retrieval" / "reranker.py",
        root / "backend" / "app" / "domains" / "evaluation" / "retrieval_benchmark.py",
        root / "backend" / "app" / "domains" / "chat" / "memory" / "conversation_memory_manager.py",
        root / "backend" / "app" / "domains" / "chat" / "intent" / "intent_classifier.py",
        root / "backend" / "app" / "domains" / "chat" / "troubleshooting" / "troubleshooting_engine.py",
        root / "backend" / "app" / "domains" / "chat" / "grounding" / "citation_mapper.py",
        root / "backend" / "app" / "domains" / "chat" / "confidence" / "confidence_scorer.py",
        root / "backend" / "app" / "domains" / "chat" / "guard" / "hallucination_guard.py",
        root / "backend" / "app" / "domains" / "chat" / "prompting" / "dynamic_prompt_builder.py",
        root / "backend" / "app" / "domains" / "chat" / "orchestration" / "conversational_response_orchestrator.py",
        root / "backend" / "alembic" / "versions" / "20260519_0003_conversation_intelligence.py",
        root / "backend" / "app" / "domains" / "interactions" / "streaming" / "streaming_response_manager.py",
        root / "backend" / "app" / "domains" / "interactions" / "websocket" / "websocket_manager.py",
        root / "backend" / "app" / "domains" / "interactions" / "async_runtime" / "async_interaction_manager.py",
        root / "backend" / "app" / "domains" / "interactions" / "session" / "session_orchestrator.py",
        root / "backend" / "app" / "domains" / "interactions" / "ingestion" / "ingestion_job_manager.py",
        root / "backend" / "app" / "api" / "routes" / "streaming.py",
        root / "backend" / "app" / "api" / "routes" / "ws.py",
        root / "backend" / "app" / "domains" / "rag" / "service.py",
        root / "backend" / "app" / "domains" / "retrieval" / "pipeline.py",
        root / "backend" / "app" / "infrastructure" / "providers" / "factory.py",
        root / "backend" / "app" / "infrastructure" / "storage" / "factory.py",
        root / "backend" / "app" / "shared" / "middleware" / "exception_handlers.py",
        root / "backend" / "app" / "api" / "routes" / "health.py",
        root / "backend" / "app" / "api" / "routes" / "upload.py",
        root / "backend" / "alembic" / "versions" / "20260519_0001_initial_schema.py",
        root / "ai-engine" / "processing" / "pdf_parser.py",
        root / "ai-engine" / "processing" / "chunker.py",
        root / "ai-engine" / "embeddings" / "embedding_model.py",
        root / "ai-engine" / "rag" / "pipeline.py",
        root / "docker-compose.yml",
    ]
    missing = [path for path in expected if not path.exists()]
    assert missing == []
