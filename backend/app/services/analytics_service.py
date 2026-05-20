from dataclasses import dataclass
from datetime import date, datetime
from statistics import mean

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis_result import AnalysisResult, AnalysisStatus
from app.models.field import Field
from app.models.upload import Upload
from app.repositories.field_repository import FieldRepository
from app.schemas.analytics import FieldAnalyticsResponse, HealthHistoryPoint


@dataclass
class AnalyticsService:
    session: AsyncSession

    def __post_init__(self) -> None:
        self.field_repository = FieldRepository(self.session)

    async def get_field_metrics(self, owner_id: str, field_id: str) -> FieldAnalyticsResponse:
        field = await self.field_repository.get_by_id(field_id)
        if field is None or field.user_id != owner_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Field not found.")

        stmt = (
            select(AnalysisResult)
            .join(Upload, AnalysisResult.upload_id == Upload.id)
            .where(Upload.field_id == field_id, AnalysisResult.status == AnalysisStatus.COMPLETED)
        )
        result = await self.session.execute(stmt)
        completed_results = [row[0] for row in result.all()]

        health_records: list[HealthHistoryPoint] = []
        ndvi_values: list[float] = []
        health_values: list[float] = []

        for analysis in completed_results:
            payload = analysis.result_payload or {}
            health = float(payload.get("health_score", 0.0))
            ndvi = payload.get("ndvi_mean")
            if ndvi is not None:
                try:
                    ndvi_values.append(float(ndvi))
                except (TypeError, ValueError):
                    pass
            if health >= 0.0:
                health_values.append(health)
            health_records.append(
                HealthHistoryPoint(
                    timestamp=analysis.updated_at,
                    health_score=health,
                    ndvi_mean=float(ndvi) if ndvi is not None else None,
                )
            )

        health_records.sort(key=lambda record: record.timestamp)
        ndvi_average = round(mean(ndvi_values), 4) if ndvi_values else 0.0
        health_score = round(mean(health_values), 4) if health_values else 0.55

        crop_stage = self._estimate_crop_stage(field, health_score)
        days_to_harvest = self._calculate_days_to_harvest(field)

        return FieldAnalyticsResponse(
            field_id=field.id,
            field_name=field.name,
            ndvi_average=ndvi_average,
            health_score=min(max(health_score, 0.0), 1.0),
            crop_stage=crop_stage,
            days_to_harvest=days_to_harvest,
            history=health_records,
        )

    def _calculate_days_to_harvest(self, field: Field) -> int:
        today = date.today()
        if field.harvest_date is not None:
            return max((field.harvest_date - today).days, 0)
        if field.sowing_date is not None:
            estimate = (field.sowing_date + (today - field.sowing_date) * 2) - today
            return max(estimate.days, 0)
        return 45

    def _estimate_crop_stage(self, field: Field, health_score: float) -> str:
        if field.sowing_date is not None and field.harvest_date is not None:
            total_days = max((field.harvest_date - field.sowing_date).days, 1)
            elapsed = max((date.today() - field.sowing_date).days, 0)
            progress = min(elapsed / total_days, 1.0)
            if progress <= 0.25:
                return "Establishment"
            if progress <= 0.5:
                return "Early vegetative"
            if progress <= 0.75:
                return "Mid vegetative"
            return "Late vegetative"

        if health_score >= 0.8:
            return "Late vegetative"
        if health_score >= 0.55:
            return "Mid vegetative"
        return "Early vegetative"
