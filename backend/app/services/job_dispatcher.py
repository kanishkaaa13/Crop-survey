from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis_result import AnalysisResult, AnalysisStatus, AnalysisType
from app.models.upload import Upload, UploadStatus
from app.schemas.analysis_jobs import AnalysisJobType, EnqueueAnalysisResponse
from app.workers import tasks as worker_tasks


class JobDispatcher:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def enqueue(self, upload_id: str, job_type: AnalysisJobType) -> EnqueueAnalysisResponse:
        upload = await self.session.get(Upload, upload_id)
        if upload is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Upload not found.")

        upload.status = UploadStatus.QUEUED
        self.session.add(upload)

        task_map = {
            AnalysisJobType.FULL: worker_tasks.run_full_analysis_pipeline,
            AnalysisJobType.PHOTOGRAMMETRY: worker_tasks.run_photogrammetry_pipeline,
            AnalysisJobType.DISEASE: worker_tasks.run_disease_detection,
            AnalysisJobType.NUTRIENT: worker_tasks.run_nutrient_analysis,
            AnalysisJobType.VEGETATION: worker_tasks.run_vegetation_analysis,
            AnalysisJobType.YIELD: worker_tasks.run_yield_prediction,
        }
        celery_task = task_map[job_type].delay(upload_id)

        analysis_type = AnalysisType(job_type.value if job_type != AnalysisJobType.FULL else "full")
        stmt = select(AnalysisResult).where(
            AnalysisResult.upload_id == upload_id,
            AnalysisResult.analysis_type == analysis_type,
        )
        analysis = (await self.session.execute(stmt)).scalar_one_or_none()
        if analysis is None:
            analysis = AnalysisResult(
                upload_id=upload_id,
                analysis_type=analysis_type,
                status=AnalysisStatus.PENDING,
            )
            self.session.add(analysis)

        analysis.status = AnalysisStatus.PENDING
        analysis.celery_task_id = celery_task.id
        await self.session.commit()

        return EnqueueAnalysisResponse(
            upload_id=upload_id,
            job_type=job_type,
            celery_task_id=celery_task.id,
            status="queued",
        )

    async def list_results(self, upload_id: str) -> list[AnalysisResult]:
        stmt = select(AnalysisResult).where(AnalysisResult.upload_id == upload_id)
        return list((await self.session.execute(stmt)).scalars().all())
