from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SerializedTable:
    text: str
    metadata: dict[str, Any]


class TableSerializer:
    def serialize(self, rows: list[list[str]], page_number: int | None = None) -> SerializedTable:
        normalized = [[cell.strip() for cell in row if cell is not None] for row in rows if row]
        lines = [" | ".join(row) for row in normalized if row]
        joined = "\n".join(lines)
        lowered = joined.lower()
        table_type = "specification" if any(word in lowered for word in ("voltage", "weight", "dimension", "rating")) else "technical_table"
        if any(word in lowered for word in ("error", "cause", "solution", "code")):
            table_type = "troubleshooting_table"
        return SerializedTable(
            text=joined,
            metadata={"page_number": page_number, "content_type": "table", "table_type": table_type},
        )

