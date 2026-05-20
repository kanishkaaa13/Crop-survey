from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np

from ai_models.core.paths import WEIGHTS_ROOT


@dataclass
class YieldPredictionResult:
    yield_t_per_ha: float
    confidence: float
    risk_score: float
    feature_importance: dict[str, float]


class YieldPredictor:
    """XGBoost yield estimator with auto-training fallback when weights are missing."""

    def __init__(self, model_path: Path | None = None) -> None:
        self.model_path = model_path or (WEIGHTS_ROOT / "yield_xgb.pkl")
        self._model = None

    def _load_model(self):
        if self._model is not None:
            return self._model
        if not self.model_path.exists():
            from ai_models.yield_prediction.train_yield_model import train_default_model

            train_default_model(self.model_path)
        self._model = joblib.load(self.model_path)
        return self._model

    def predict(
        self,
        ndvi_mean: float,
        canopy_coverage: float,
        biomass_index: float,
        health_score: float,
        rainfall_mm: float,
        temperature_c: float,
    ) -> YieldPredictionResult:
        model = self._load_model()
        features = np.array(
            [[ndvi_mean, canopy_coverage, biomass_index, health_score, rainfall_mm, temperature_c]],
            dtype=np.float32,
        )
        prediction = float(model.predict(features)[0])
        confidence = float(min(0.98, max(0.55, 0.65 + health_score * 0.25)))
        risk_score = float(max(0.0, min(1.0, 1.0 - confidence + (0.35 - ndvi_mean))))

        importance = {}
        if hasattr(model, "feature_importances_"):
            labels = [
                "ndvi_mean",
                "canopy_coverage",
                "biomass_index",
                "health_score",
                "rainfall_mm",
                "temperature_c",
            ]
            for label, value in zip(labels, model.feature_importances_):
                importance[label] = float(value)

        return YieldPredictionResult(
            yield_t_per_ha=prediction,
            confidence=confidence,
            risk_score=risk_score,
            feature_importance=importance,
        )

    def save_report(self, result: YieldPredictionResult, output_dir: Path) -> str:
        output_dir.mkdir(parents=True, exist_ok=True)
        report_path = output_dir / "yield_prediction.json"
        report_path.write_text(
            json.dumps(
                {
                    "yield_t_per_ha": result.yield_t_per_ha,
                    "confidence": result.confidence,
                    "risk_score": result.risk_score,
                    "feature_importance": result.feature_importance,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return str(report_path)
