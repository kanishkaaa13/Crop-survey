import sys
from pathlib import Path

from celery import Celery
from kombu import Queue

# Ensure imports work from both backend and repo roots.
BACKEND_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[2]
for path in (str(BACKEND_ROOT), str(REPO_ROOT)):
    if path not in sys.path:
        sys.path.insert(0, path)

from core.config import get_settings
from workers.base_task import BaseTask

settings = get_settings()

celery_app = Celery(
    "agrovision",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "workers.tasks.analysis_tasks",
        "workers.tasks.photogrammetry_tasks",
        "workers.tasks.ml_tasks",
    ],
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
    task_queues=[
        Queue("agrovision.default"),
        Queue("agrovision.analysis"),
        Queue("agrovision.photogrammetry"),
        Queue("agrovision.ml"),
    ],
    task_routes={
        "workers.tasks.analysis_tasks.run_analysis_task": {"queue": "agrovision.analysis"},
        "workers.tasks.photogrammetry_tasks.run_photogrammetry_task": {"queue": "agrovision.photogrammetry"},
        "workers.tasks.ml_tasks.run_ml_inference": {"queue": "agrovision.ml"},
    },
)

celery_app.Task = BaseTask
celery_app.conf.worker_pool = "solo"
celery_app.conf.worker_concurrency = 1
