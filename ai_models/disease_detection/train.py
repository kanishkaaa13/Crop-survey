"""Train YOLOv8 disease detector. Run from repo root with ML venv active."""

from __future__ import annotations

import argparse
from pathlib import Path

from ai_models.core.paths import DATASETS_RAW_ROOT, WEIGHTS_ROOT


def train(data_yaml: Path, epochs: int, image_size: int) -> Path:
    from ultralytics import YOLO

    model = YOLO("yolov8n.pt")
    results = model.train(
        data=str(data_yaml),
        epochs=epochs,
        imgsz=image_size,
        project=str(WEIGHTS_ROOT / "runs"),
        name="disease_detection",
        exist_ok=True,
    )
    best_weights = Path(results.save_dir) / "weights" / "best.pt"
    target = WEIGHTS_ROOT / "disease_yolov8.pt"
    target.write_bytes(best_weights.read_bytes())
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Train AgroVision disease YOLO model.")
    parser.add_argument(
        "--data",
        type=Path,
        default=DATASETS_RAW_ROOT / "disease" / "data.yaml",
        help="Ultralytics dataset YAML path.",
    )
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--imgsz", type=int, default=640)
    args = parser.parse_args()

    if not args.data.exists():
        raise FileNotFoundError(
            f"Dataset config not found at {args.data}. Place a YOLO dataset under datasets/raw/disease/."
        )

    output = train(args.data, args.epochs, args.imgsz)
    print(f"Saved trained weights to {output}")


if __name__ == "__main__":
    main()
