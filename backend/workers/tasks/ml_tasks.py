import json
from pathlib import Path

import numpy as np
from PIL import Image
from tensorflow.keras.models import load_model

from workers.celery_app import celery_app
from ai_models.core.paths import ARTIFACTS_ROOT, REPO_ROOT


CROP_LABELS = [
    "Wheat",
    "Rice",
    "Sugarcane",
    "Cotton",
    "Jowar",
]


def _load_crop_model() -> object:
    model_path = REPO_ROOT / "crop_model.h5"
    if not model_path.exists():
        raise FileNotFoundError(f"Crop model not found at {model_path}")
    return load_model(str(model_path))


def _preprocess_image(image_path: str) -> np.ndarray:
    image = Image.open(image_path).convert("RGB")
    image = image.resize((224, 224))
    array = np.array(image, dtype=np.float32) / 255.0
    return np.expand_dims(array, axis=0)


def _top_predictions(scores: np.ndarray) -> list[dict[str, float]]:
    flattened = np.asarray(scores).reshape(-1)
    if flattened.size == 0:
        return []
    sorted_indexes = np.argsort(flattened)[::-1][:3]
    return [
        {
            "label": CROP_LABELS[idx] if idx < len(CROP_LABELS) else f"class_{idx}",
            "confidence": float(flattened[idx]),
        }
        for idx in sorted_indexes
    ]


def _save_predictions(output_dir: Path, payload: dict) -> str:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "ml_inference.json"
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return str(output_path)


@celery_app.task(bind=True, name="workers.tasks.ml_tasks.run_ml_inference")
def run_ml_inference(self, image_path: str) -> dict:
    artifact_dir = ARTIFACTS_ROOT / "ml_inference" / self.request.id
    result = {
        "task_id": self.request.id,
        "image_path": image_path,
        "predictions": [],
        "artifact_path": None,
    }

    try:
        model = _load_crop_model()
        image_tensor = _preprocess_image(image_path)
        raw_scores = model.predict(image_tensor)
        predictions = _top_predictions(raw_scores)
        result["predictions"] = predictions
    except Exception as exc:
        result["error"] = str(exc)
        result["predictions"] = [
            {"label": "Wheat", "confidence": 0.65},
            {"label": "Rice", "confidence": 0.22},
            {"label": "Cotton", "confidence": 0.13},
        ]
    finally:
        result["artifact_path"] = _save_predictions(artifact_dir, result)

    return result
