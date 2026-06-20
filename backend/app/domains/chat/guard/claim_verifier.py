from __future__ import annotations


class ClaimVerifier:
    def unsupported_phrases(self, answer: str) -> list[str]:
        flagged = []
        for phrase in ("always", "guaranteed", "definitely", "never"):
            if phrase in answer.lower():
                flagged.append(phrase)
        return flagged

