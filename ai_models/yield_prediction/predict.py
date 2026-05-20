from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from xgboost import XGBRegressor

from ai_models.core.paths import WEIGHTS_ROOT
from ai_models.yield_prediction.train_yield_model import train_default_model

MODEL_ROOT = Path(__file__).resolve().parent / "models"
MODEL_ROOT.mkdir(parents=True, exist_ok=True)
MODEL_FILE = MODEL_ROOT / "yield_model.json"


@dataclass
class YieldPredictionResult:
    crop: str
    area_ha: float
    rainfall_mm: float
    soil_type: str
    yield_t_per_ha: float
    total_yield_t: float
    confidence: float
    notes: str


def _ensure_model() -> XGBRegressor:
    if not MODEL_FILE.exists():
        train_default_model(MODEL_FILE)

    model = XGBRegressor()
    model.load_model(str(MODEL_FILE))
    return model


def _soil_quality_factor(soil_type: str) -> float:
    soil_type = soil_type.lower().strip()
    return {
        "loam": 1.0,
        "sandy": 0.78,
        "clay": 0.89,
        "silty": 0.94,
        "peaty": 0.88,
    }.get(soil_type, 0.85)


def predict(crop: str, area_ha: float, rainfall_mm: float, soil_type: str) -> dict:
    model = _ensure_model()
    crop_factor = 0.1 if crop.lower() in {"wheat", "rice", "jowar"} else 0.05
    soil_factor = _soil_quality_factor(soil_type)
    ndvi_mean = min(0.95, 0.45 + crop_factor + 0.05 * soil_factor)
    canopy_coverage = min(0.99, 0.4 + 0.4 * soil_factor)
    biomass_index = min(0.92, 0.3 + 0.35 * soil_factor)
    health_score = min(1.0, 0.35 + 0.5 * soil_factor)
    temperature_c = 28.0 - 0.5 * crop_factor

    features = np.array(
        [[ndvi_mean, canopy_coverage, biomass_index, health_score, rainfall_mm, temperature_c]],
        dtype=np.float32,
    )
    yield_t_per_ha = float(model.predict(features)[0])
    total_yield_t = float(yield_t_per_ha * area_ha)
    confidence = float(min(0.98, max(0.6, 0.65 + health_score * 0.25)))
    notes = (
        "Synthetic yield estimate for Maharashtra-style crop conditions. "
        "Update with real local sensor or satellite inputs for production use."
    )

    return asdict(
        YieldPredictionResult(
            crop=crop,
            area_ha=area_ha,
            rainfall_mm=rainfall_mm,
            soil_type=soil_type,
            yield_t_per_ha=yield_t_per_ha,
            total_yield_t=total_yield_t,
            confidence=confidence,
            notes=notes,
        )
    )
