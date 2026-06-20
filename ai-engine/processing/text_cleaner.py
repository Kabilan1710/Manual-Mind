from __future__ import annotations

import re


class TextCleaner:
    def clean(self, text: str) -> str:
        without_hyphen_breaks = re.sub(r"-\s*\n\s*", "", text or "")
        without_line_break_noise = re.sub(r"(?<!\n)\n(?!\n)", " ", without_hyphen_breaks)
        normalized_spaces = re.sub(r"[ \t]+", " ", without_line_break_noise)
        normalized_blank_lines = re.sub(r"\n{3,}", "\n\n", normalized_spaces)
        return normalized_blank_lines.strip()

