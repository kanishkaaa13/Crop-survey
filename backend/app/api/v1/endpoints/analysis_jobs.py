from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db_session
from app.schemas.analysis_jobs import (
    AnalysisResultResponse,
    EnqueueAnalysisRequest,
    EnqueueAnalysisResponse,
)
from app.schemas.user import UserResponse
from app.services.job_dispatcher import JobDispatcher


router = APIRouter()


@router.post("/enqueue", response_model=EnqueueAnalysisResponse)
async def enqueue_analysis(
    payload: EnqueueAnalysisRequest,
    _: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> EnqueueAnalysisResponse:
    dispatcher = JobDispatcher(session)
    return await dispatcher.enqueue(payload.upload_id, payload.job_type)


@router.get("/{upload_id}", response_model=list[AnalysisResultResponse])
async def list_analysis_results(
    upload_id: str,
    _: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[AnalysisResultResponse]:
    dispatcher = JobDispatcher(session)
    results = await dispatcher.list_results(upload_id)
    return [AnalysisResultResponse.model_validate(item) for item in results]
