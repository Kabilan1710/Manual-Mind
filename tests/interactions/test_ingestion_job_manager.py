from app.domains.interactions.ingestion.ingestion_job_manager import IngestionJobManager


def test_ingestion_job_manager_tracks_job_state():
    manager = IngestionJobManager()
    job = manager.create_job({"filename": "manual.pdf"})
    updated = manager.update(job["job_id"], status="processing", progress=50, details={"stage": "ocr"})
    assert updated["status"] == "processing"
    assert manager.get(job["job_id"])["progress"] == 50

