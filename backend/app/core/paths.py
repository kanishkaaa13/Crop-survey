from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
BACKEND_ROOT = REPO_ROOT / "backend"
AI_MODELS_ROOT = REPO_ROOT / "ai_models"
UPLOADS_ROOT = REPO_ROOT / "uploads"
EXPORTS_ROOT = REPO_ROOT / "exports"
DATASETS_RAW_ROOT = REPO_ROOT / "datasets" / "raw"
DATASETS_PROCESSED_ROOT = REPO_ROOT / "datasets" / "processed"
WEIGHTS_ROOT = AI_MODELS_ROOT / "weights"
ARTIFACTS_ROOT = AI_MODELS_ROOT / "artifacts"


def ensure_runtime_dirs() -> None:
    for path in (
        UPLOADS_ROOT,
        EXPORTS_ROOT,
        DATASETS_RAW_ROOT,
        DATASETS_PROCESSED_ROOT,
        WEIGHTS_ROOT,
        ARTIFACTS_ROOT,
    ):
        path.mkdir(parents=True, exist_ok=True)
