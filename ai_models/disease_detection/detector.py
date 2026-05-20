from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

from ai_models.core.paths import WEIGHTS_ROOT


DISEASE_LABELS = [
    "leaf_blight",
    "rust",
    "mildew",
    "bacterial_spot",
    "healthy",
]


@dataclass
class Detection:
    label: str
    confidence: float
    bbox: list[int]


@dataclass
class DiseaseDetectionResult:
    detections: list[Detection] = field(default_factory=list)
    annotated_image_path: str | None = None
    summary: dict[str, float] = field(default_factory=dict)


class DiseaseDetector:
    """YOLOv8 inference with deterministic OpenCV fallback for environments without trained weights."""

    def __init__(self, weights_path: Path | None = None, confidence_threshold: float = 0.35) -> None:
        self.weights_path = weights_path or (WEIGHTS_ROOT / "disease_yolov8.pt")
        self.confidence_threshold = confidence_threshold
        self._model = None

    def _load_yolo(self):
        if self._model is not None:
            return self._model
        if not self.weights_path.exists():
            return None
        from ultralytics import YOLO

        self._model = YOLO(str(self.weights_path))
        return self._model

    def detect(self, image_path: Path, output_dir: Path) -> DiseaseDetectionResult:
        output_dir.mkdir(parents=True, exist_ok=True)
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Unable to read image: {image_path}")

        model = self._load_yolo()
        detections: list[Detection] = []

        if model is not None:
            results = model.predict(source=image, conf=self.confidence_threshold, verbose=False)
            for result in results:
                boxes = result.boxes
                if boxes is None:
                    continue
                for box in boxes:
                    class_id = int(box.cls.item())
                    label = DISEASE_LABELS[class_id] if class_id < len(DISEASE_LABELS) else f"class_{class_id}"
                    confidence = float(box.conf.item())
                    x1, y1, x2, y2 = [int(value) for value in box.xyxy[0].tolist()]
                    detections.append(Detection(label=label, confidence=confidence, bbox=[x1, y1, x2, y2]))
        else:
            detections = self._opencv_fallback(image)

        annotated = image.copy()
        for detection in detections:
            x1, y1, x2, y2 = detection.bbox
            color = (0, 180, 0) if detection.label == "healthy" else (0, 0, 220)
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                annotated,
                f"{detection.label} {detection.confidence:.2f}",
                (x1, max(20, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                color,
                2,
                cv2.LINE_AA,
            )

        annotated_path = output_dir / "disease_annotated.jpg"
        cv2.imwrite(str(annotated_path), annotated)

        summary = self._build_summary(detections)
        summary_path = output_dir / "disease_summary.json"
        summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

        return DiseaseDetectionResult(
            detections=detections,
            annotated_image_path=str(annotated_path),
            summary=summary,
        )

    def _opencv_fallback(self, image: np.ndarray) -> list[Detection]:
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        masks = {
            "leaf_blight": cv2.inRange(hsv, (25, 40, 40), (45, 255, 255)),
            "rust": cv2.inRange(hsv, (5, 80, 80), (20, 255, 255)),
            "mildew": cv2.inRange(hsv, (70, 20, 180), (100, 80, 255)),
            "bacterial_spot": cv2.inRange(hsv, (0, 70, 40), (10, 255, 255)),
        }

        detections: list[Detection] = []
        height, width = image.shape[:2]
        for label, mask in masks.items():
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for contour in contours:
                area = cv2.contourArea(contour)
                if area < 250:
                    continue
                x, y, w, h = cv2.boundingRect(contour)
                confidence = min(0.95, area / float(width * height) * 12.0)
                detections.append(Detection(label=label, confidence=confidence, bbox=[x, y, x + w, y + h]))

        if not detections:
            detections.append(
                Detection(label="healthy", confidence=0.82, bbox=[10, 10, width - 10, height - 10])
            )
        return detections

    @staticmethod
    def _build_summary(detections: list[Detection]) -> dict[str, float]:
        summary = {label: 0.0 for label in DISEASE_LABELS}
        for detection in detections:
            summary[detection.label] = max(summary.get(detection.label, 0.0), detection.confidence)
        return summary
