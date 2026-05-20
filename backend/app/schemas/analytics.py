from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HealthHistoryPoint(BaseModel):
    timestamp: datetime
    health_score: float
    ndvi_mean: float | None = None


class FieldAnalyticsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    field_id: str
    field_name: str
    ndvi_average: float
    health_score: float
    crop_stage: str
    days_to_harvest: int
    history: list[HealthHistoryPoint]
