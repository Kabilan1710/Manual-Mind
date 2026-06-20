from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from fastapi import UploadFile

from app.domains.ingestion.validators import ManualUploadValidator
from app.domains.ingestion.chunking.semantic_chunker import SemanticChunk, SemanticChunker
from app.domains.ingestion.metadata.metadata_enrichment_service import MetadataEnrichmentService
from app.domains.ingestion.ocr.ocr_pipeline import OCRPipeline
from app.domains.ingestion.structure.document_structure_analyzer import DocumentStructureAnalyzer
from app.domains.ingestion.tables.table_parser import TableParser
from app.domains.manuals.service import ManualService
from app.infrastructure.config import Settings, settings
from app.infrastructure.logging import get_logger
from app.infrastructure.providers.protocols import EmbeddingProvider, VectorProvider
from app.infrastructure.storage.protocols import StorageProvider
from app.shared.exceptions import IngestionError
from app.shared.utils.retry import retry_async
from app.shared.utils.timing import measure_time

from processing.chunker import TextChunker
from processing.pdf_parser import PDFParser


logger = get_logger("ingestion.pipeline")


@dataclass(frozen=True)
class IngestionResult:
    manual_id: int
    file_path: str
    filename: str
    size_bytes: int
    indexed_chunk_count: int


class IngestionOrchestrator:
    """Commercial ingestion pipeline: upload, validate, extract, chunk, embed, index, persist."""

    def __init__(
        self,
        manual_service: ManualService,
        storage_provider: StorageProvider,
        embedding_provider: EmbeddingProvider,
        vector_provider: VectorProvider,
        config: Settings = settings,
        validator: ManualUploadValidator | None = None,
        pdf_parser: PDFParser | None = None,
        chunker: TextChunker | None = None,
        structure_analyzer: DocumentStructureAnalyzer | None = None,
        semantic_chunker: SemanticChunker | None = None,
        metadata_enricher: MetadataEnrichmentService | None = None,
        ocr_pipeline: OCRPipeline | None = None,
        table_parser: TableParser | None = None,
    ) -> None:
        self.manual_service = manual_service
        self.storage_provider = storage_provider
        self.embedding_provider = embedding_provider
        self.vector_provider = vector_provider
        self.config = config
        self.validator = validator or ManualUploadValidator()
        self.pdf_parser = pdf_parser or PDFParser()
        self.chunker = chunker or TextChunker(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
        )
        self.structure_analyzer = structure_analyzer or DocumentStructureAnalyzer()
        self.semantic_chunker = semantic_chunker or SemanticChunker(max_chars=config.chunk_size + 300)
        self.metadata_enricher = metadata_enricher or MetadataEnrichmentService()
        self.ocr_pipeline = ocr_pipeline or OCRPipeline()
        self.table_parser = table_parser or TableParser()

    async def ingest_manual(
        self,
        file: UploadFile,
        device_name: str,
        brand: str | None,
        model: str | None,
        index_document: bool = True,
    ) -> IngestionResult:
        pipeline_id = f"manual:{device_name}:{file.filename}"
        logger.info("ingestion_started", pipeline_id=pipeline_id)

        try:
            self.validator.validate_pdf(file)
            stored = await self.storage_provider.save_stream(
                file.file,
                file.filename or "manual.pdf",
                self.config.max_upload_bytes,
            )
            manual = self.manual_service.register_manual(
                device_name=device_name,
                brand=brand,
                model=model,
                file_path=stored.relative_path,
            )
            indexed_count = 0
            if index_document:
                indexed_count = await self._extract_chunk_embed_index(stored.path, manual.id)
        except Exception as exc:
            if isinstance(exc, IngestionError):
                raise
            raise IngestionError("Manual ingestion failed.", {"pipeline_id": pipeline_id}) from exc

        logger.info(
            "ingestion_completed",
            pipeline_id=pipeline_id,
            manual_id=manual.id,
            indexed_chunk_count=indexed_count,
        )
        return IngestionResult(
            manual_id=manual.id,
            file_path=manual.file_path,
            filename=stored.filename,
            size_bytes=stored.size_bytes,
            indexed_chunk_count=indexed_count,
        )

    async def _extract_chunk_embed_index(self, file_path, manual_id: int) -> int:
        async def operation() -> int:
            with measure_time() as extraction_timer:
                parsed = self.pdf_parser.parse(file_path)
                parsed = await self.ocr_pipeline.apply_if_needed(file_path, parsed)
            logger.info(
                "pdf_extracted",
                manual_id=manual_id,
                page_count=parsed.get("total_pages"),
                ocr_applied=parsed.get("metadata", {}).get("ocr_applied", False),
                extraction_quality=parsed.get("metadata", {}).get("extraction_quality"),
                duration_ms=extraction_timer.duration_ms,
            )

            with measure_time() as structure_timer:
                structure = self.structure_analyzer.analyze(parsed)
            logger.info(
                "document_structure_detected",
                manual_id=manual_id,
                section_count=len(structure.sections),
                content_types=structure.content_types,
                duration_ms=structure_timer.duration_ms,
            )

            with measure_time() as table_timer:
                tables = self.table_parser.parse(file_path)
            logger.info("tables_processed", manual_id=manual_id, table_count=len(tables), duration_ms=table_timer.duration_ms)

            with measure_time() as metadata_timer:
                enriched_metadata = self.metadata_enricher.enrich_document(
                    parsed_document=parsed,
                    section_titles=structure.section_titles,
                    tables=tables,
                )
            logger.info(
                "metadata_enriched",
                manual_id=manual_id,
                error_code_count=len(enriched_metadata.get("error_codes", [])),
                duration_ms=metadata_timer.duration_ms,
            )
            self.manual_service.persist_semantic_metadata(manual_id, enriched_metadata)

            with measure_time() as chunk_timer:
                semantic_chunks = self.semantic_chunker.chunk_sections(
                    structure.sections,
                    base_metadata={
                        "manual_id": manual_id,
                        "source": str(file_path),
                        **enriched_metadata,
                    },
                )
                for table in tables:
                    semantic_chunks.append(
                        SemanticChunk(
                            text=table.text,
                            metadata={
                                "manual_id": manual_id,
                                "source": str(file_path),
                                **enriched_metadata,
                                **table.metadata,
                                "chunk_id": f"table-{manual_id}-{len(semantic_chunks) + 1}",
                                "section_name": "Extracted Tables",
                                "section_type": table.metadata.get("table_type", "table"),
                                "semantic_tags": ["table", table.metadata.get("table_type", "technical_table")],
                                "content_priority": 88,
                            },
                            quality_score=self.semantic_chunker.evaluator.score(table.text),
                        )
                    )
                semantic_chunks = semantic_chunks[: self.config.max_chunks_per_document]
            logger.info(
                "semantic_chunks_created",
                manual_id=manual_id,
                chunk_count=len(semantic_chunks),
                avg_quality=round(sum(chunk.quality_score for chunk in semantic_chunks) / max(1, len(semantic_chunks)), 3),
                duration_ms=chunk_timer.duration_ms,
            )

            if not semantic_chunks:
                return 0

            texts = [chunk.text for chunk in semantic_chunks]
            metadatas: list[dict[str, Any]] = [
                {**chunk.metadata, "chunk_quality_score": chunk.quality_score}
                for chunk in semantic_chunks
            ]
            embeddings = await self.embedding_provider.embed_batch(texts)
            await self.vector_provider.add_vectors(embeddings, texts, metadatas)
            return len(semantic_chunks)

        return await retry_async(operation, attempts=2)
