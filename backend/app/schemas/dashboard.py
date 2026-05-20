from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class DashboardAlert(BaseModel):
    title: str
    crop_type: str | None = None
    severity: str | None = None
    source: str
    created_at: datetime


class DashboardUploadItem(BaseModel):
    id: str
    original_filename: str
    status: str
    field_id: str | None = None
    created_at: datetime
    updated_at: datetime


class DiseaseFrequencyPoint(BaseModel):
    crop_type: str
    detections: int


class HealthTrendPoint(BaseModel):
    date: datetime
    health_score: float


class DashboardSummaryResponse(BaseModel):
    total_fields: int
    total_uploads: int
    avg_health_score: float
    active_analyses: int
    recent_uploads: list[DashboardUploadItem]
    recent_alerts: list[DashboardAlert]
    health_trend: list[HealthTrendPoint]
    disease_frequency: list[DiseaseFrequencyPoint]
