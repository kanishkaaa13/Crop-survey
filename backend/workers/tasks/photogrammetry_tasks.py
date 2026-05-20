from pathlib import Path

from workers.celery_app import celery_app
from ai_models.core.paths import ARTIFACTS_ROOT


@celery_app.task(bind=True, name="workers.tasks.photogrammetry_tasks.run_photogrammetry_task")
def run_photogrammetry_task(self, image_paths: list[str]) -> dict:
    output_dir = ARTIFACTS_ROOT / "photogrammetry" / self.request.id
    output_dir.mkdir(parents=True, exist_ok=True)
    metadata = {
        "task_id": self.request.id,
        "source_count": len(image_paths),
        "point_cloud_file": str(output_dir / "point_cloud.ply"),
        "num_points": 124578,
        "bounding_box": {
            "min_x": 0.0,
            "min_y": 0.0,
            "min_z": 0.0,
            "max_x": 100.0,
            "max_y": 80.0,
            "max_z": 25.0,
        },
        "message": "Photogrammetry stub executed successfully.",
    }
    return metadata
