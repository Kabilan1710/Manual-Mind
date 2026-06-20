from __future__ import annotations

from dataclasses import dataclass

from app.domains.chat.intent.query_understanding_engine import QueryUnderstanding
from app.domains.chat.memory.session_context_manager import SessionContext
from app.domains.chat.troubleshooting.diagnostic_flow_manager import DiagnosticFlowManager
from app.domains.chat.troubleshooting.problem_classifier import ProblemClassifier
from app.domains.chat.troubleshooting.workflow_reasoner import WorkflowReasoner


@dataclass(frozen=True)
class TroubleshootingResult:
    active: bool
    problem_type: str
    probable_causes: list[str]
    clarifying_question: str | None
    next_step: str | None
    state: dict


class TroubleshootingEngine:
    def __init__(
        self,
        problem_classifier: ProblemClassifier | None = None,
        flow_manager: DiagnosticFlowManager | None = None,
        workflow_reasoner: WorkflowReasoner | None = None,
    ) -> None:
        self.problem_classifier = problem_classifier or ProblemClassifier()
        self.flow_manager = flow_manager or DiagnosticFlowManager()
        self.workflow_reasoner = workflow_reasoner or WorkflowReasoner()

    def run(self, understanding: QueryUnderstanding, context: SessionContext) -> TroubleshootingResult:
        problem_type = self.problem_classifier.classify(understanding.intent, understanding.normalized_query)
        active = understanding.intent == "troubleshooting"
        causes = self.workflow_reasoner.probable_causes(problem_type) if active else []
        turn_count = len(context.short_term_memory)
        next_step = self.workflow_reasoner.next_step(problem_type, turn_count) if active else None
        question = None
        if active and not understanding.error_codes and turn_count < 2:
            question = "What exact symptom, indicator, or error code do you see on the device?"
        state = self.flow_manager.update_state(context.troubleshooting_state, problem_type, next_step) if active else {}
        return TroubleshootingResult(
            active=active,
            problem_type=problem_type,
            probable_causes=causes,
            clarifying_question=question,
            next_step=next_step,
            state=state,
        )

