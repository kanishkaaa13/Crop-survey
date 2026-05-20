from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.analysis_result import AnalysisResult, AnalysisStatus, AnalysisType
from app.models.upload import Upload, UploadStatus


class AnalysisStore:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_upload(self, upload_id: str) -> Upload | None:
        return self.session.get(Upload, upload_id)

    def set_upload_status(self, upload: Upload, status: UploadStatus, error_message: str | None = None) -> None:
        upload.status = status
        upload.error_message = error_message
        upload.updated_at = datetime.now(timezone.utc)
        self.session.add(upload)

    def get_or_create_analysis(self, upload_id: str, analysis_type: AnalysisType) -> AnalysisResult:
        stmt = select(AnalysisResult).where(
            AnalysisResult.upload_id == upload_id,
            AnalysisResult.analysis_type == analysis_type,
        )
        existing = self.session.execute(stmt).scalar_one_or_none()
        if existing:
            return existing

        entity = AnalysisResult(upload_id=upload_id, analysis_type=analysis_type, status=AnalysisStatus.PENDING)
        self.session.add(entity)
        self.session.flush()
        return entity

    def mark_analysis_running(self, analysis: AnalysisResult, celery_task_id: str | None = None) -> None:
        analysis.status = AnalysisStatus.RUNNING
        analysis.celery_task_id = celery_task_id
        analysis.error_message = None
        analysis.updated_at = datetime.now(timezone.utc)
        self.session.add(analysis)

    def mark_analysis_completed(
        self,
        analysis: AnalysisResult,
        result_payload: dict,
        artifact_paths: dict | None = None,
    ) -> None:
        analysis.status = AnalysisStatus.COMPLETED
        analysis.result_payload = result_payload
        analysis.artifact_paths = artifact_paths or {}
        analysis.error_message = None
        analysis.updated_at = datetime.now(timezone.utc)
        self.session.add(analysis)

    def mark_analysis_failed(self, analysis: AnalysisResult, error_message: str) -> None:
        analysis.status = AnalysisStatus.FAILED
        analysis.error_message = error_message
        analysis.updated_at = datetime.now(timezone.utc)
        self.session.add(analysis)
