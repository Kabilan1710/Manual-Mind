from __future__ import annotations

from app.domains.manuals.repository import ManualRepository
from app.models.manual import Manual
from app.shared.exceptions import ApplicationError


class ManualService:
    """Manual metadata use cases."""

    def __init__(self, repository: ManualRepository) -> None:
        self.repository = repository

    def register_manual(
        self,
        device_name: str,
        brand: str | None,
        model: str | None,
        file_path: str,
    ) -> Manual:
        return self.repository.create(device_name, brand, model, file_path)

    def list_manuals(self) -> list[Manual]:
        return self.repository.list()

    def get_manual(self, manual_id: int) -> Manual:
        manual = self.repository.get(manual_id)
        if manual is None:
            raise ApplicationError("Manual not found.", code="manual_not_found", status_code=404)
        return manual

    def persist_semantic_metadata(self, manual_id: int, metadata: dict) -> Manual:
        manual = self.repository.update_semantic_metadata(
            manual_id=manual_id,
            semantic_metadata=metadata,
            device_category=metadata.get("device_category"),
            brand=metadata.get("device_brand"),
            model=metadata.get("device_model"),
        )
        if manual is None:
            raise ApplicationError("Manual not found.", code="manual_not_found", status_code=404)
        return manual
