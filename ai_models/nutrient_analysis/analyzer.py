from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

from ai_models.core.paths import WEIGHTS_ROOT


NUTRIENT_LABELS = [
    "nitrogen_deficiency",
    "phosphorus_deficiency",
    "potassium_deficiency",
    "healthy",
]


@dataclass
class NutrientScore:
    label: str
    severity: float
    confidence: float


@dataclass
class NutrientAnalysisResult:
    scores: list[NutrientScore] = field(default_factory=list)
    heatmap_path: str | None = None
    mask_path: str | None = None
    channel_stats: dict[str, float] = field(default_factory=dict)


class NutrientAnalyzer:
    """CNN-ready nutrient analyzer with RGB vegetation channel heuristics and heatmap export."""

    def __init__(self, weights_path: Path | None = None) -> None:
        self.weights_path = weights_path or (WEIGHTS_ROOT / "nutrient_cnn.pt")
        self._torch_model = None

    def _load_torch_model(self):
        if self._torch_model is not None:
            return self._torch_model
        if not self.weights_path.exists():
            return None
        import torch
        import torch.nn as nn

        class NutrientCNN(nn.Module):
            def __init__(self) -> None:
                super().__init__()
                self.features = nn.Sequential(
                    nn.Conv2d(3, 16, kernel_size=3, padding=1),
                    nn.ReLU(),
                    nn.MaxPool2d(2),
                    nn.Conv2d(16, 32, kernel_size=3, padding=1),
                    nn.ReLU(),
                    nn.AdaptiveAvgPool2d((1, 1)),
                )
                self.classifier = nn.Linear(32, len(NUTRIENT_LABELS))

            def forward(self, x):
                x = self.features(x)
                x = x.view(x.size(0), -1)
                return self.classifier(x)

        model = NutrientCNN()
        state = torch.load(self.weights_path, map_location="cpu")
        model.load_state_dict(state)
        model.eval()
        self._torch_model = model
        return self._torch_model

    def analyze(self, image_path: Path, output_dir: Path) -> NutrientAnalysisResult:
        output_dir.mkdir(parents=True, exist_ok=True)
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Unable to read image: {image_path}")

        channel_stats = self._channel_statistics(image)
        scores = self._infer_scores(image, channel_stats)
        heatmap, mask = self._build_heatmap(image, scores)

        heatmap_path = output_dir / "nutrient_heatmap.png"
        mask_path = output_dir / "nutrient_mask.png"
        cv2.imwrite(str(heatmap_path), heatmap)
        cv2.imwrite(str(mask_path), mask)

        report_path = output_dir / "nutrient_report.json"
        report_path.write_text(
            json.dumps(
                {
                    "scores": [score.__dict__ for score in scores],
                    "channel_stats": channel_stats,
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        return NutrientAnalysisResult(
            scores=scores,
            heatmap_path=str(heatmap_path),
            mask_path=str(mask_path),
            channel_stats=channel_stats,
        )

    def _infer_scores(self, image: np.ndarray, channel_stats: dict[str, float]) -> list[NutrientScore]:
        model = self._load_torch_model()
        if model is not None:
            import torch
            import torch.nn.functional as F

            resized = cv2.resize(image, (224, 224))
            tensor = torch.from_numpy(resized[:, :, ::-1].copy()).float().permute(2, 0, 1).unsqueeze(0) / 255.0
            with torch.no_grad():
                logits = model(tensor)
                probabilities = F.softmax(logits, dim=1).squeeze(0).tolist()
            return [
                NutrientScore(
                    label=label,
                    severity=float(probabilities[index]),
                    confidence=float(probabilities[index]),
                )
                for index, label in enumerate(NUTRIENT_LABELS)
            ]

        green_ratio = channel_stats["green_ratio"]
        red_ratio = channel_stats["red_ratio"]
        blue_ratio = channel_stats["blue_ratio"]

        return [
            NutrientScore(
                label="nitrogen_deficiency",
                severity=float(max(0.0, 0.65 - green_ratio)),
                confidence=float(min(0.95, 0.5 + (0.45 - green_ratio))),
            ),
            NutrientScore(
                label="phosphorus_deficiency",
                severity=float(max(0.0, red_ratio - 0.35)),
                confidence=float(min(0.95, 0.45 + (red_ratio - 0.3))),
            ),
            NutrientScore(
                label="potassium_deficiency",
                severity=float(max(0.0, blue_ratio - 0.30)),
                confidence=float(min(0.95, 0.45 + (blue_ratio - 0.25))),
            ),
            NutrientScore(
                label="healthy",
                severity=float(min(1.0, green_ratio)),
                confidence=float(min(0.95, 0.4 + green_ratio)),
            ),
        ]

    @staticmethod
    def _channel_statistics(image: np.ndarray) -> dict[str, float]:
        b, g, r = cv2.split(image.astype(np.float32))
        total = float(r.sum() + g.sum() + b.sum() + 1e-6)
        return {
            "red_mean": float(r.mean()),
            "green_mean": float(g.mean()),
            "blue_mean": float(b.mean()),
            "red_ratio": float(r.sum() / total),
            "green_ratio": float(g.sum() / total),
            "blue_ratio": float(b.sum() / total),
        }

    @staticmethod
    def _build_heatmap(image: np.ndarray, scores: list[NutrientScore]) -> tuple[np.ndarray, np.ndarray]:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        vegetation = cv2.inRange(cv2.cvtColor(image, cv2.COLOR_BGR2HSV), (25, 30, 30), (95, 255, 255))
        severity = max((score.severity for score in scores if score.label != "healthy"), default=0.2)
        heat = cv2.applyColorMap(
            cv2.normalize((gray.astype(np.float32) * severity).astype(np.uint8), None, 0, 255, cv2.NORM_MINMAX),
            cv2.COLORMAP_JET,
        )
        overlay = cv2.addWeighted(image, 0.55, heat, 0.45, 0)
        return overlay, vegetation
