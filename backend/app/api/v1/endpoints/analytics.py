from fastapi import APIRouter, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db_session
from app.schemas.analytics import FieldAnalyticsResponse
from app.schemas.user import UserResponse
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/field/{field_id}", response_model=FieldAnalyticsResponse, tags=["analytics"])
async def get_field_analytics(
    field_id: str = Path(..., min_length=36, max_length=36),
    current_user: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> FieldAnalyticsResponse:
    service = AnalyticsService(session)
    return await service.get_field_metrics(current_user.id, field_id)
