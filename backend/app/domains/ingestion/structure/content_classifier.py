from __future__ import annotations

import re


class ContentClassifier:
    """Classify technical manual content for section-aware retrieval."""

    patterns = {
        "troubleshooting": re.compile(r"\b(troubleshoot|problem|cause|solution|symptom|does not|failed)\b", re.I),
        "warning": re.compile(r"\b(warning|danger|caution|risk|electric shock|do not)\b", re.I),
        "setup": re.compile(r"\b(setup|install|mount|connect|configure|first use|assembly)\b", re.I),
        "maintenance": re.compile(r"\b(maintain|clean|replace|service|lubricat|inspect|periodic)\b", re.I),
        "error_code": re.compile(r"\b(error|fault|code|e-?\d{2,4}|[A-Z]{1,4}-\d{2,4})\b", re.I),
        "faq": re.compile(r"\b(faq|frequently asked|question|answer)\b", re.I),
        "specification": re.compile(r"\b(specification|rating|voltage|current|dimension|weight|capacity)\b", re.I),
        "instruction": re.compile(r"\b(step|press|hold|select|turn|remove|insert|tighten)\b", re.I),
    }

    def classify(self, text: str, title: str | None = None) -> str:
        haystack = f"{title or ''}\n{text}"
        scores = {name: len(pattern.findall(haystack)) for name, pattern in self.patterns.items()}
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else "general"

    def tags(self, text: str) -> list[str]:
        return [name for name, pattern in self.patterns.items() if pattern.search(text)]

