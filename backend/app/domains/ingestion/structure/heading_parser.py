from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class HeadingCandidate:
    title: str
    level: int
    page_number: int | None = None


class HeadingParser:
    """Detect likely technical-manual headings without binding to one vendor layout."""

    _numbered = re.compile(r"^(\d+(?:\.\d+)*)\s+(.{3,120})$")

    def parse_line(self, line: str, page_number: int | None = None) -> HeadingCandidate | None:
        text = line.strip()
        if not text or len(text) > 140:
            return None
        numbered = self._numbered.match(text)
        if numbered:
            return HeadingCandidate(
                title=numbered.group(2).strip(),
                level=numbered.group(1).count(".") + 1,
                page_number=page_number,
            )
        letters = [char for char in text if char.isalpha()]
        if len(letters) >= 4 and sum(char.isupper() for char in letters) / len(letters) > 0.75:
            return HeadingCandidate(title=text.title(), level=1, page_number=page_number)
        keywords = ("setup", "installation", "maintenance", "troubleshooting", "warning", "faq", "specification")
        if any(text.lower().startswith(keyword) for keyword in keywords):
            return HeadingCandidate(title=text, level=2, page_number=page_number)
        return None

