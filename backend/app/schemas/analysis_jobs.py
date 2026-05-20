from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class AnalysisJobType(str, Enum):
    FULL = "full"
    PHOTOGRAMMETRY = "photogrammetry"
    DISEASE = "disease"
    NUTRIENT = "nutrient"
    VEGETATION = "vegetation"
    YIELD = "yield"


class EnqueueAnalysisRequest(BaseModel):
    upload_id: str = Field(min_length=36, max_length=36)
    job_type: AnalysisJobType = AnalysisJobType.FULL


class EnqueueAnalysisResponse(BaseModel):
    upload_id: str
    job_type: AnalysisJobType
    celery_task_id: str
    status: str


class AnalysisResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    upload_id: str
    analysis_type: str
    status: str
    celery_task_id: str | None
    result_payload: dict | None
    artifact_paths: dict | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime
