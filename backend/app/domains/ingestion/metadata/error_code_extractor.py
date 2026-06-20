from __future__ import annotations

import re


class ErrorCodeExtractor:
    patterns = [
        re.compile(r"\bE-?\d{2,4}\b", re.I),
        re.compile(r"\bF-?\d{2,4}\b", re.I),
        re.compile(r"\b[A-Z]{2,5}-\d{2,5}\b"),
    ]

    def extract(self, text: str) -> list[str]:
        codes: set[str] = set()
        for pattern in self.patterns:
            codes.update(match.group(0).upper() for match in pattern.finditer(text))
        return sorted(codes)

