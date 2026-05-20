from fastapi import APIRouter

from app.api.v1.endpoints.analysis_jobs import router as analysis_jobs_router
from app.api.v1.endpoints.analytics import router as analytics_router
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.fields import router as fields_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.uploads import router as uploads_router
from app.api.v1.endpoints.weather import router as weather_router
from app.api.v1.endpoints.dashboard import router as dashboard_router


router = APIRouter()
router.include_router(health_router, tags=["health"])
router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(analysis_jobs_router, prefix="/analysis-jobs", tags=["analysis-jobs"])
router.include_router(fields_router, prefix="/fields", tags=["fields"])
router.include_router(uploads_router, prefix="/uploads", tags=["uploads"])
router.include_router(analytics_router, prefix="/analytics", tags=["analytics"])
router.include_router(weather_router, prefix="/weather", tags=["weather"])
router.include_router(dashboard_router, prefix="/dashboard", tags=["dashboard"])
