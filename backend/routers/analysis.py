from celery.result import AsyncResult
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from workers.celery_app import celery_app


class EnqueueAnalysisRequest(BaseModel):
    upload_id: str


class EnqueueAnalysisResponse(BaseModel):
    task_id: str


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    result: dict | None = None
    error: str | None = None


router = APIRouter()


@router.post("/enqueue", response_model=EnqueueAnalysisResponse, status_code=status.HTTP_202_ACCEPTED)
async def enqueue_analysis(payload: EnqueueAnalysisRequest) -> EnqueueAnalysisResponse:
    task = celery_app.send_task(
        "workers.tasks.analysis_tasks.run_analysis_task",
        args=[payload.upload_id],
        queue="agrovision.analysis",
    )
    return EnqueueAnalysisResponse(task_id=task.id)


@router.get("/{task_id}/status", response_model=TaskStatusResponse)
async def analysis_status(task_id: str) -> TaskStatusResponse:
    result = AsyncResult(task_id, app=celery_app)
    if result.state == "PENDING":
        return TaskStatusResponse(task_id=task_id, status="PENDING")

    response = TaskStatusResponse(task_id=task_id, status=result.state)
    if result.successful():
        response.result = result.result if isinstance(result.result, dict) else {"payload": result.result}
    elif result.failed():
        response.error = str(result.result)
    return response
