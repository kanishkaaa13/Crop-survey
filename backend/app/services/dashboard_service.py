from collections import defaultdict
from datetime import date, datetime, timedelta
from statistics import mean

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis_result import AnalysisResult, AnalysisStatus
from app.models.field import Field
from app.models.upload import Upload
from app.schemas.dashboard import (
    DashboardAlert,
    DashboardUploadItem,
    DashboardSummaryResponse,
    DiseaseFrequencyPoint,
    HealthTrendPoint,
)

ACTIVE_ANALYSIS_STATUSES = {AnalysisStatus.PENDING, AnalysisStatus.RUNNING}


class DashboardService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_summary(self, owner_id: str) -> DashboardSummaryResponse:
        total_fields = await self._count_fields(owner_id)
        total_uploads = await self._count_uploads(owner_id)
        active_analyses = await self._count_active_analyses(owner_id)
        recent_uploads = await self._load_recent_uploads(owner_id)
        health_trend = await self._build_health_trend(owner_id)
        disease_frequency = await self._build_disease_frequency(owner_id)
        recent_alerts = await self._load_recent_alerts(owner_id)

        avg_health_score = self._calculate_average_health(health_trend)

        return DashboardSummaryResponse(
            total_fields=total_fields,
            total_uploads=total_uploads,
            avg_health_score=avg_health_score,
            active_analyses=active_analyses,
            recent_uploads=recent_uploads,
            recent_alerts=recent_alerts,
            health_trend=health_trend,
            disease_frequency=disease_frequency,
        )

    async def _count_fields(self, owner_id: str) -> int:
        stmt = select(func.count()).select_from(Field).where(Field.user_id == owner_id)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def _count_uploads(self, owner_id: str) -> int:
        stmt = select(func.count()).select_from(Upload).where(Upload.user_id == owner_id)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def _count_active_analyses(self, owner_id: str) -> int:
        stmt = (
            select(func.count())
            .select_from(AnalysisResult)
            .join(Upload, AnalysisResult.upload_id == Upload.id)
            .where(Upload.user_id == owner_id, AnalysisResult.status.in_(ACTIVE_ANALYSIS_STATUSES))
        )
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def _load_recent_uploads(self, owner_id: str) -> list[DashboardUploadItem]:
        stmt = (
            select(Upload)
            .where(Upload.user_id == owner_id)
            .order_by(Upload.created_at.desc())
            .limit(10)
        )
        result = await self.session.execute(stmt)
        return [
            DashboardUploadItem(
                id=upload.id,
                original_filename=upload.original_filename,
                status=upload.status.value,
                field_id=upload.field_id,
                created_at=upload.created_at,
                updated_at=upload.updated_at,
            )
            for upload, in result.all()
        ]

    async def _build_health_trend(self, owner_id: str) -> list[HealthTrendPoint]:
        stmt = (
            select(AnalysisResult.updated_at, AnalysisResult.result_payload)
            .join(Upload, AnalysisResult.upload_id == Upload.id)
            .where(
                Upload.user_id == owner_id,
                AnalysisResult.status == AnalysisStatus.COMPLETED,
                AnalysisResult.result_payload.is_not(None),
            )
            .order_by(AnalysisResult.updated_at.asc())
        )
        result = await self.session.execute(stmt)
        values_by_day: dict[date, list[float]] = defaultdict(list)

        for updated_at, payload in result.all():
            payload = payload or {}
            health = payload.get("health_score")
            try:
                if health is not None:
                    values_by_day[updated_at.date()].append(float(health))
            except (TypeError, ValueError):
                continue

        today = date.today()
        trend: list[HealthTrendPoint] = []
        for delta in range(29, -1, -1):
            day = today - timedelta(days=delta)
            day_values = values_by_day.get(day, [])
            trend.append(HealthTrendPoint(date=day, health_score=round(mean(day_values), 4) if day_values else 0.0))

        return trend

    async def _build_disease_frequency(self, owner_id: str) -> list[DiseaseFrequencyPoint]:
        stmt = (
            select(Field.crop_type, AnalysisResult.result_payload)
            .join(Upload, AnalysisResult.upload_id == Upload.id)
            .join(Field, Upload.field_id == Field.id)
            .where(Upload.user_id == owner_id, AnalysisResult.status == AnalysisStatus.COMPLETED)
        )
        result = await self.session.execute(stmt)
        frequency: dict[str, int] = defaultdict(int)

        for crop_type, payload in result.all():
            payload = payload or {}
            detections = self._extract_detection_count(payload)
            if detections > 0:
                frequency[crop_type or "Unknown"] += detections

        return [DiseaseFrequencyPoint(crop_type=crop, detections=count) for crop, count in sorted(frequency.items(), key=lambda item: item[1], reverse=True)]

    async def _load_recent_alerts(self, owner_id: str) -> list[DashboardAlert]:
        stmt = (
            select(Field.crop_type, AnalysisResult.analysis_type, AnalysisResult.updated_at, AnalysisResult.result_payload)
            .join(Upload, AnalysisResult.upload_id == Upload.id)
            .outerjoin(Field, Upload.field_id == Field.id)
            .where(Upload.user_id == owner_id, AnalysisResult.status == AnalysisStatus.COMPLETED)
            .order_by(AnalysisResult.updated_at.desc())
            .limit(20)
        )
        result = await self.session.execute(stmt)

        alerts: list[DashboardAlert] = []
        for crop_type, analysis_type, updated_at, payload in result.all():
            payload = payload or {}
            alert_candidates = self._extract_alerts(payload)
            for alert in alert_candidates:
                alerts.append(
                    DashboardAlert(
                        title=alert["title"],
                        crop_type=alert.get("crop_type") or crop_type,
                        severity=alert.get("severity"),
                        source=analysis_type,
                        created_at=updated_at,
                    )
                )
                if len(alerts) >= 10:
                    break
            if len(alerts) >= 10:
                break

        return alerts

    def _extract_detection_count(self, payload: dict) -> int:
        if isinstance(payload.get("detected_diseases"), list):
            return len(payload["detected_diseases"])
        if isinstance(payload.get("alerts"), list):
            return len(payload["alerts"])
        if isinstance(payload.get("diseases"), list):
            return len(payload["diseases"])
        return 0

    def _extract_alerts(self, payload: dict) -> list[dict]:
        candidates = []
        for key in ("alerts", "detected_diseases", "diseases"):
            value = payload.get(key)
            if isinstance(value, dict):
                candidates.append(value)
            elif isinstance(value, list):
                candidates.extend([item for item in value if isinstance(item, dict)])

        if candidates:
            sanitized: list[dict] = []
            for item in candidates:
                sanitized.append(
                    {
                        "title": item.get("name") or item.get("disease") or item.get("title") or "Pest / disease alert",
                        "crop_type": item.get("crop_type"),
                        "severity": item.get("severity") or item.get("confidence") or "moderate",
                    }
                )
            return sanitized

        return []

    def _calculate_average_health(self, trend: list[HealthTrendPoint]) -> float:
        scores = [point.health_score for point in trend if point.health_score > 0]
        if not scores:
            return 0.0
        return round(mean(scores), 4)
