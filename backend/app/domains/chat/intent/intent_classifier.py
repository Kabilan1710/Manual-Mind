from __future__ import annotations

import re


class IntentClassifier:
    patterns = {
        "troubleshooting": re.compile(r"\b(error|fault|problem|not working|won't|failed|issue|fix)\b", re.I),
        "installation_help": re.compile(r"\b(install|setup|mount|connect|wire|pair)\b", re.I),
        "maintenance_guidance": re.compile(r"\b(maintain|clean|replace|service|inspect)\b", re.I),
        "specification_lookup": re.compile(r"\b(spec|specification|voltage|weight|size|capacity|dimension)\b", re.I),
        "warranty_policy": re.compile(r"\b(warranty|policy|return|coverage)\b", re.I),
        "configuration_support": re.compile(r"\b(configure|setting|parameter|mode|calibrate)\b", re.I),
    }

    def classify(self, query: str) -> str:
        scores = {intent: len(pattern.findall(query)) for intent, pattern in self.patterns.items()}
        winner = max(scores, key=scores.get)
        return winner if scores[winner] > 0 else "general_support"

