import sys
from pathlib import Path

from celery import Celery

from app.core.config import get_settings
from app.core.paths import REPO_ROOT, ensure_runtime_dirs


settings = get_settings()

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

ensure_runtime_dirs()

celery_app = Celery(
    "agrovision",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    result_extended=True,
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    broker_connection_retry_on_startup=True,
    task_default_queue="agrovision.default",
    task_routes={
        "app.workers.tasks.run_full_analysis_pipeline": {"queue": "agrovision.analysis"},
        "app.workers.tasks.run_photogrammetry_pipeline": {"queue": "agrovision.photogrammetry"},
        "app.workers.tasks.run_disease_detection": {"queue": "agrovision.ml"},
        "app.workers.tasks.run_nutrient_analysis": {"queue": "agrovision.ml"},
        "app.workers.tasks.run_vegetation_analysis": {"queue": "agrovision.ml"},
        "app.workers.tasks.run_yield_prediction": {"queue": "agrovision.ml"},
    },
)

# Windows 11: prefork is unavailable; solo runs tasks in-process (safe for OpenCV/Open3D).
celery_app.conf.worker_pool = "solo"
celery_app.conf.worker_concurrency = 1
