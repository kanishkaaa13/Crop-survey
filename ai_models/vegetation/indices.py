from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np


@dataclass
class VegetationAnalysisResult:
    ndvi_mean: float
    ndre_mean: float
    exg_mean: float
    canopy_coverage: float
    biomass_index: float
    overlay_path: str | None = None
    indices_map_path: str | None = None
    arrays: dict[str, list[float]] = field(default_factory=dict)


class VegetationAnalyzer:
    """RGB-based vegetation index approximations for drone and smartphone imagery."""

    def analyze(self, image_path: Path, output_dir: Path) -> VegetationAnalysisResult:
        output_dir.mkdir(parents=True, exist_ok=True)
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Unable to read image: {image_path}")

        b, g, r = cv2.split(image.astype(np.float32))
        red = r / 255.0
        green = g / 255.0
        blue = b / 255.0

        nir_proxy = 1.15 * green + 0.25 * red - 0.10 * blue
        red_edge_proxy = 0.85 * green + 0.35 * red - 0.15 * blue

        ndvi = (nir_proxy - red) / (nir_proxy + red + 1e-6)
        ndre = (nir_proxy - red_edge_proxy) / (nir_proxy + red_edge_proxy + 1e-6)
        exg = 2.0 * green - red - blue

        vegetation_mask = ndvi > 0.25
        canopy_coverage = float(np.mean(vegetation_mask))
        biomass_index = float(np.mean(ndvi[vegetation_mask])) if np.any(vegetation_mask) else float(np.mean(ndvi))

        ndvi_norm = cv2.normalize(ndvi, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        overlay = cv2.applyColorMap(ndvi_norm, cv2.COLORMAP_GN_COLOR)
        blended = cv2.addWeighted(image, 0.45, overlay, 0.55, 0)

        overlay_path = output_dir / "vegetation_overlay.png"
        indices_map_path = output_dir / "vegetation_indices.png"
        cv2.imwrite(str(overlay_path), blended)
        cv2.imwrite(str(indices_map_path), overlay)

        result = VegetationAnalysisResult(
            ndvi_mean=float(np.mean(ndvi)),
            ndre_mean=float(np.mean(ndre)),
            exg_mean=float(np.mean(exg)),
            canopy_coverage=canopy_coverage,
            biomass_index=biomass_index,
            overlay_path=str(overlay_path),
            indices_map_path=str(indices_map_path),
            arrays={
                "ndvi_histogram": np.histogram(ndvi, bins=16, range=(-1, 1))[0].astype(float).tolist(),
                "ndre_histogram": np.histogram(ndre, bins=16, range=(-1, 1))[0].astype(float).tolist(),
            },
        )

        report_path = output_dir / "vegetation_report.json"
        report_path.write_text(
            json.dumps(
                {
                    "ndvi_mean": result.ndvi_mean,
                    "ndre_mean": result.ndre_mean,
                    "exg_mean": result.exg_mean,
                    "canopy_coverage": result.canopy_coverage,
                    "biomass_index": result.biomass_index,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return result
