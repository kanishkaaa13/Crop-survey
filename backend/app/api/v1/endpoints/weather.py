from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db_session
from app.schemas.user import UserResponse
from app.schemas.weather import WeatherResponse
from app.services.weather_service import WeatherService

router = APIRouter()


@router.get("/", response_model=WeatherResponse, tags=["weather"])
async def get_weather(
    lat: float = Query(..., ge=-90.0, le=90.0),
    lng: float = Query(..., ge=-180.0, le=180.0),
    _: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> WeatherResponse:
    service = WeatherService()
    return await service.get_weather(lat, lng)
