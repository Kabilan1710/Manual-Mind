from __future__ import annotations


class ResponseFormatter:
    def format(
        self,
        answer: str,
        citations: list[dict],
        troubleshooting: dict,
        warnings: list[str],
    ) -> str:
        parts = [answer.strip()]
        if troubleshooting.get("next_step"):
            parts.append(f"Next diagnostic step: {troubleshooting['next_step']}")
        if troubleshooting.get("clarifying_question"):
            parts.append(f"Clarifying question: {troubleshooting['clarifying_question']}")
        if citations:
            parts.append("Citations: " + ", ".join(citation["citation_id"] for citation in citations[:4]))
        if warnings:
            parts.append("Warnings: " + " | ".join(warnings))
        return "\n\n".join(part for part in parts if part)

