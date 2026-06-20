from __future__ import annotations

from dataclasses import dataclass

from app.domains.chat.confidence.confidence_scorer import ConfidenceScorer
from app.domains.chat.grounding.answer_validator import AnswerValidator
from app.domains.chat.grounding.grounding_engine import GroundingEngine
from app.domains.chat.grounding.response_formatter import ResponseFormatter
from app.domains.chat.intent.query_understanding_engine import QueryUnderstandingEngine
from app.domains.chat.intent.task_router import TaskRouter
from app.domains.chat.memory.conversation_memory_manager import ConversationMemoryManager
from app.domains.chat.memory.memory_retriever import MemoryRetriever
from app.domains.chat.troubleshooting.troubleshooting_engine import TroubleshootingEngine
from app.domains.chat.prompting.conversation_prompt_manager import ConversationPromptManager
from app.domains.chat.guard.hallucination_guard import HallucinationGuard
from app.domains.retrieval.pipeline import RetrievalPipeline
from app.infrastructure.logging import get_logger
from app.infrastructure.providers.protocols import LLMProvider
from app.shared.utils.timing import measure_time


logger = get_logger("chat.orchestrator")


@dataclass(frozen=True)
class ConversationalResponse:
    session_id: str
    intent: str
    answer: str
    formatted_response: str
    citations: list[dict]
    confidence: dict
    troubleshooting: dict
    warnings: list[str]
    source_chunks: list
    retrieval_trace: dict


class ConversationalResponseOrchestrator:
    def __init__(
        self,
        memory_manager: ConversationMemoryManager,
        retrieval_pipeline: RetrievalPipeline,
        llm_provider: LLMProvider,
        understanding_engine: QueryUnderstandingEngine | None = None,
        task_router: TaskRouter | None = None,
        troubleshooting_engine: TroubleshootingEngine | None = None,
        memory_retriever: MemoryRetriever | None = None,
        grounding_engine: GroundingEngine | None = None,
        answer_validator: AnswerValidator | None = None,
        confidence_scorer: ConfidenceScorer | None = None,
        hallucination_guard: HallucinationGuard | None = None,
        prompt_manager: ConversationPromptManager | None = None,
        response_formatter: ResponseFormatter | None = None,
    ) -> None:
        self.memory_manager = memory_manager
        self.retrieval_pipeline = retrieval_pipeline
        self.llm_provider = llm_provider
        self.understanding_engine = understanding_engine or QueryUnderstandingEngine()
        self.task_router = task_router or TaskRouter()
        self.troubleshooting_engine = troubleshooting_engine or TroubleshootingEngine()
        self.memory_retriever = memory_retriever or MemoryRetriever()
        self.grounding_engine = grounding_engine or GroundingEngine()
        self.answer_validator = answer_validator or AnswerValidator()
        self.confidence_scorer = confidence_scorer or ConfidenceScorer()
        self.hallucination_guard = hallucination_guard or HallucinationGuard()
        self.prompt_manager = prompt_manager or ConversationPromptManager()
        self.response_formatter = response_formatter or ResponseFormatter()

    async def respond(
        self,
        question: str,
        top_k: int,
        session_id: str | None = None,
        user_id: int | None = None,
        device_name: str | None = None,
        device_type: str | None = None,
    ) -> ConversationalResponse:
        with measure_time() as pipeline_timer:
            memory_context = self.memory_manager.load(session_id, user_id, device_name, device_type)
            understanding = self.understanding_engine.understand(question)
            troubleshooting = self.troubleshooting_engine.run(understanding, memory_context)
            plan = self.task_router.route(understanding.intent, top_k)
            retrieval = await self.retrieval_pipeline.retrieve(
                query=understanding.normalized_query,
                top_k=plan.top_k,
                metadata_filters=plan.metadata_filters,
            )
            grounded_context, citations = self.grounding_engine.assemble(retrieval.chunks)
            memory_prompt = self.memory_retriever.memory_prompt(memory_context)

            provisional_confidence = {"needs_clarification": False}
            prompt = self.prompt_manager.build(
                question=understanding.normalized_query,
                memory=memory_prompt,
                grounded_context=grounded_context,
                intent=understanding.intent,
                troubleshooting={
                    "active": troubleshooting.active,
                    "problem_type": troubleshooting.problem_type,
                    "probable_causes": troubleshooting.probable_causes,
                    "next_step": troubleshooting.next_step,
                    "clarifying_question": troubleshooting.clarifying_question,
                },
                low_confidence=bool(provisional_confidence["needs_clarification"]),
            )
            with measure_time() as llm_timer:
                answer = await self.llm_provider.generate(prompt)

            warnings = self.answer_validator.validate(answer, citations)
            warnings.extend(self.hallucination_guard.validate(answer, grounded_context, citations))
            confidence = self.confidence_scorer.score(answer, citations, retrieval.chunks, warnings)
            if confidence.get("needs_clarification"):
                prompt = self.prompt_manager.build(
                    question=understanding.normalized_query,
                    memory=memory_prompt,
                    grounded_context=grounded_context,
                    intent=understanding.intent,
                    troubleshooting={
                        "active": troubleshooting.active,
                        "problem_type": troubleshooting.problem_type,
                        "probable_causes": troubleshooting.probable_causes,
                        "next_step": troubleshooting.next_step,
                        "clarifying_question": troubleshooting.clarifying_question,
                    },
                    low_confidence=True,
                )
                answer = await self.llm_provider.generate(prompt)
                warnings = self.answer_validator.validate(answer, citations)
                warnings.extend(self.hallucination_guard.validate(answer, grounded_context, citations))
                confidence = self.confidence_scorer.score(answer, citations, retrieval.chunks, warnings)

            formatted = self.response_formatter.format(
                answer=answer,
                citations=citations,
                troubleshooting={
                    "active": troubleshooting.active,
                    "problem_type": troubleshooting.problem_type,
                    "next_step": troubleshooting.next_step,
                    "clarifying_question": troubleshooting.clarifying_question,
                    "probable_causes": troubleshooting.probable_causes,
                },
                warnings=warnings,
            )

            self.memory_manager.persist(
                context=memory_context,
                confidence_score=float(confidence["answer_confidence"]),
                troubleshooting_state=troubleshooting.state,
                memory_state={
                    "last_intent": understanding.intent,
                    "last_problem_type": troubleshooting.problem_type,
                    "last_error_codes": understanding.error_codes,
                },
            )

        logger.info(
            "conversation_response_completed",
            session_id=memory_context.session_id,
            intent=understanding.intent,
            chunk_count=len(retrieval.chunks),
            citation_count=len(citations),
            answer_confidence=confidence["answer_confidence"],
            hallucination_risk=confidence["hallucination_risk"],
            llm_duration_ms=llm_timer.duration_ms,
            pipeline_duration_ms=pipeline_timer.duration_ms,
        )

        return ConversationalResponse(
            session_id=memory_context.session_id,
            intent=understanding.intent,
            answer=answer,
            formatted_response=formatted,
            citations=citations,
            confidence=confidence,
            troubleshooting={
                "active": troubleshooting.active,
                "problem_type": troubleshooting.problem_type,
                "probable_causes": troubleshooting.probable_causes,
                "clarifying_question": troubleshooting.clarifying_question,
                "next_step": troubleshooting.next_step,
            },
            warnings=warnings,
            source_chunks=retrieval.chunks,
            retrieval_trace={
                "intent": understanding.intent,
                "error_codes": understanding.error_codes,
                "retrieved_chunk_ids": [chunk.metadata.get("chunk_id") for chunk in retrieval.chunks],
                "citation_ids": [citation["citation_id"] for citation in citations],
                "confidence": confidence,
            },
        )

