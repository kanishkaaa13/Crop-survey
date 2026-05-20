"""Train default XGBoost yield model with synthetic agronomic features."""

from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor

from ai_models.core.paths import WEIGHTS_ROOT


FEATURE_COLUMNS = [
    "ndvi_mean",
    "canopy_coverage",
    "biomass_index",
    "health_score",
    "rainfall_mm",
    "temperature_c",
]


def build_training_frame(sample_count: int = 1200, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    frame = pd.DataFrame(
        {
            "ndvi_mean": rng.uniform(0.2, 0.9, sample_count),
            "canopy_coverage": rng.uniform(0.15, 0.95, sample_count),
            "biomass_index": rng.uniform(0.1, 0.85, sample_count),
            "health_score": rng.uniform(0.3, 1.0, sample_count),
            "rainfall_mm": rng.uniform(20, 220, sample_count),
            "temperature_c": rng.uniform(18, 38, sample_count),
        }
    )
    frame["yield_t_per_ha"] = (
        1.8
        + 4.2 * frame["ndvi_mean"]
        + 2.1 * frame["canopy_coverage"]
        + 1.4 * frame["biomass_index"]
        + 1.6 * frame["health_score"]
        + 0.004 * frame["rainfall_mm"]
        - 0.03 * np.abs(frame["temperature_c"] - 28.0)
        + rng.normal(0.0, 0.25, sample_count)
    )
    return frame


def train_default_model(output_path: Path | None = None) -> Path:
    output = output_path or (WEIGHTS_ROOT / "yield_xgb.pkl")
    frame = build_training_frame()
    x_train, x_test, y_train, y_test = train_test_split(
        frame[FEATURE_COLUMNS],
        frame["yield_t_per_ha"],
        test_size=0.2,
        random_state=42,
    )
    model = XGBRegressor(
        n_estimators=250,
        max_depth=5,
        learning_rate=0.08,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="reg:squarederror",
        random_state=42,
    )
    model.fit(x_train, y_train)
    score = model.score(x_test, y_test)
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output)
    print(f"Yield model trained. R2 on holdout: {score:.3f}. Saved to {output}")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Train AgroVision yield XGBoost model.")
    parser.add_argument("--output", type=Path, default=WEIGHTS_ROOT / "yield_xgb.pkl")
    args = parser.parse_args()
    train_default_model(args.output)


if __name__ == "__main__":
    main()
