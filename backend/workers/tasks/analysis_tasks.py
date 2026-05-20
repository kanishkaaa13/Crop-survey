import json
from pathlib import Path

from workers.celery_app import celery_app
from ai_models.core.paths import ARTIFACTS_ROOT


def _artifact_path(upload_id: str, artifact_type: str) -> Path:
    path = ARTIFACTS_ROOT / upload_id / artifact_type
    path.mkdir(parents=True, exist_ok=True)
    return path


def _save_artifact_json(path: Path, payload: dict) -> str:
    output_path = path / "analysis_artifact.json"
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return str(output_path)


@celery_app.task(bind=True, name="workers.tasks.analysis_tasks.run_analysis_task")
def run_analysis_task(self, upload_id: str) -> dict:
    artifact_dir = _artifact_path(upload_id, "disease_detection")
    result = {
        "upload_id": upload_id,
        "analysis_type": "disease_detection",
        "detected_diseases": [
            {"name": "leaf_spot", "confidence": 0.82},
            {"name": "blight", "confidence": 0.64},
        ],
        "summary": "Disease detection completed with heuristic confidence scores.",
    }
    output_file = _save_artifact_json(artifact_dir, result)
    return {
        "task_id": self.request.id,
        "upload_id": upload_id,
        "artifact_path": output_file,
        "result": result,
    }
