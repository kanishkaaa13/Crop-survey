from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
UPLOADS_ROOT = REPO_ROOT / "uploads"
EXPORTS_ROOT = REPO_ROOT / "exports"
DATASETS_RAW_ROOT = REPO_ROOT / "datasets" / "raw"
DATASETS_PROCESSED_ROOT = REPO_ROOT / "datasets" / "processed"
WEIGHTS_ROOT = REPO_ROOT / "ai_models" / "weights"
ARTIFACTS_ROOT = REPO_ROOT / "ai_models" / "artifacts"

for path in (WEIGHTS_ROOT, ARTIFACTS_ROOT):
    path.mkdir(parents=True, exist_ok=True)
