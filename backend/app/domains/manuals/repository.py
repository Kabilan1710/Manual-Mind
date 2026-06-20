from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.manual import Manual


class ManualRepository:
    """Persistence boundary for manual metadata."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        device_name: str,
        brand: str | None,
        model: str | None,
        file_path: str,
    ) -> Manual:
        manual = Manual(device_name=device_name, brand=brand, model=model, file_path=file_path)
        self.db.add(manual)
        self.db.commit()
        self.db.refresh(manual)
        return manual

    def list(self) -> list[Manual]:
        return list(self.db.query(Manual).order_by(Manual.uploaded_at.desc()).all())

    def get(self, manual_id: int) -> Manual | None:
        return self.db.query(Manual).filter(Manual.id == manual_id).first()

    def update_semantic_metadata(
        self,
        manual_id: int,
        semantic_metadata: dict,
        device_category: str | None = None,
        brand: str | None = None,
        model: str | None = None,
    ) -> Manual | None:
        manual = self.get(manual_id)
        if manual is None:
            return None
        manual.semantic_metadata = semantic_metadata
        manual.device_category = device_category or manual.device_category
        manual.brand = brand or manual.brand
        manual.model = model or manual.model
        self.db.commit()
        self.db.refresh(manual)
        return manual
