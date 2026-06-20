from __future__ import annotations


class RetrievalBatcher:
    def batch(self, queries: list[str], batch_size: int = 4) -> list[list[str]]:
        return [queries[index : index + batch_size] for index in range(0, len(queries), batch_size)]

