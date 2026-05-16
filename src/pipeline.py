import glob
import json
import os
import zipfile
import tarfile
from datetime import datetime

import kagglehub
import pandas as pd
from .model_utils import predict_from_photo

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CROP_RULES_PATH = os.path.join(ROOT_DIR, "data", "crop_rules.json")
GEO_DATASET_ID = "srinivas1/agricuture-crops-production-in-india"
GEO_DATA_PATH = os.path.join(ROOT_DIR, "data", "geo_dataset")

with open(CROP_RULES_PATH, encoding="utf-8") as f:
    CROP_RULES = json.load(f)

DEFAULT_REGION_PRIORS = {
    "Maharashtra": {
        "Kharif": {"Rice": 0.35, "Soybean": 0.25, "Sugarcane": 0.2, "Cotton": 0.1, "Maize": 0.1},
        "Rabi": {"Wheat": 0.45, "Sugarcane": 0.25, "Soybean": 0.15, "Maize": 0.1, "Cotton": 0.05},
        "Zaid": {"Sugarcane": 0.35, "Maize": 0.25, "Soybean": 0.2, "Rice": 0.1, "Cotton": 0.1}
    },
    "India": {
        "Kharif": {"Rice": 0.3, "Maize": 0.2, "Soybean": 0.2, "Sugarcane": 0.15, "Cotton": 0.15},
        "Rabi": {"Wheat": 0.4, "Sugarcane": 0.25, "Soybean": 0.15, "Maize": 0.1, "Cotton": 0.1},
        "Zaid": {"Sugarcane": 0.3, "Maize": 0.25, "Soybean": 0.2, "Rice": 0.15, "Cotton": 0.1}
    }
}

DISEASE_MAP = {
    "Sugarcane": ["Stem borer", "Red rot"],
    "Cotton": ["Aphids", "Leaf curl virus"],
    "Wheat": ["Rust", "Powdery mildew"],
    "Rice": ["Blast", "Brown spot"],
    "Maize": ["Stem borer", "Gray leaf spot"],
    "Soybean": ["Rust", "Yellow mosaic virus"]
}


def _ensure_dir(path):
    os.makedirs(path, exist_ok=True)
    return path


def _extract_archive(archive_path, destination):
    if zipfile.is_zipfile(archive_path):
        with zipfile.ZipFile(archive_path, "r") as archive:
            archive.extractall(destination)
        return destination
    if tarfile.is_tarfile(archive_path):
        with tarfile.open(archive_path, "r:*") as archive:
            archive.extractall(destination)
        return destination
    return None


def _download_dataset(dataset_id, destination_root):
    _ensure_dir(destination_root)
    try:
        downloaded = kagglehub.dataset_download(dataset_id)
    except Exception as ex:
        print(f"⚠️ Could not download geo dataset {dataset_id}: {ex}")
        return None

    downloaded_path = os.path.abspath(downloaded)
    if os.path.isdir(downloaded_path):
        return downloaded_path

    extracted_dir = os.path.join(destination_root, os.path.splitext(os.path.basename(downloaded_path))[0])
    if not os.path.exists(extracted_dir):
        extracted = _extract_archive(downloaded_path, extracted_dir)
        if extracted:
            try:
                os.remove(downloaded_path)
            except Exception:
                pass
            return extracted_dir
    return None


def _get_geo_dataset_root():
    if os.path.isdir(GEO_DATA_PATH) and os.listdir(GEO_DATA_PATH):
        return GEO_DATA_PATH
    return _download_dataset(GEO_DATASET_ID, GEO_DATA_PATH)


def _load_geo_priors():
    dataset_root = _get_geo_dataset_root()
    if not dataset_root:
        return None

    csv_files = glob.glob(os.path.join(dataset_root, "**", "*.csv"), recursive=True)
    if not csv_files:
        return None

    for csv_file in csv_files:
        try:
            df = pd.read_csv(csv_file)
        except Exception:
            continue

        cols = [c.lower() for c in df.columns]
        state_col = next((c for c in df.columns if "state" in c.lower()), None)
        crop_col = next((c for c in df.columns if "crop" in c.lower()), None)
        prod_col = next((c for c in df.columns if "product" in c.lower() or "prod" in c.lower()), None)

        if not state_col or not crop_col or not prod_col:
            continue

        df = df[[state_col, crop_col, prod_col]].dropna()
        try:
            df[prod_col] = pd.to_numeric(df[prod_col], errors="coerce")
        except Exception:
            continue
        df = df.dropna(subset=[prod_col])
        if df.empty:
            continue

        grouped = df.groupby([state_col, crop_col])[prod_col].sum().reset_index()
        region_priors = {"India": {}}
        for state, group in grouped.groupby(state_col):
            crop_scores = group.sort_values(prod_col, ascending=False)
            total = float(crop_scores[prod_col].sum())
            if total <= 0:
                continue
            region_priors[state] = {
                row[crop_col]: float(row[prod_col]) / total
                for _, row in crop_scores.head(8).iterrows()
            }
            region_priors[state] = dict(sorted(region_priors[state].items(), key=lambda x: x[1], reverse=True))
            for crop, score in region_priors[state].items():
                region_priors["India"][crop] = region_priors["India"].get(crop, 0.0) + score

        if region_priors["India"]:
            total = float(sum(region_priors["India"].values()))
            region_priors["India"] = {crop: score / total for crop, score in region_priors["India"].items()}
            return region_priors

    return None


REGION_PRIORS = _load_geo_priors() or DEFAULT_REGION_PRIORS


def season_from_date(dt):
    if isinstance(dt, str):
        dt = datetime.fromisoformat(dt)
    month = dt.month
    if month in (6, 7, 8, 9):
        return "Kharif"
    if month in (10, 11, 12, 1, 2, 3):
        return "Rabi"
    return "Zaid"


def detect_region(lat, lon):
    if 16 <= lat <= 22 and 72 <= lon <= 80:
        return "Maharashtra"
    return "India"


def geo_crop_scores(lat, lon, season):
    region = detect_region(lat, lon)
    priors_for_region = REGION_PRIORS.get(region, REGION_PRIORS.get("India", {}))
    if not priors_for_region:
        priors_for_region = DEFAULT_REGION_PRIORS["India"][season]
    else:
        priors_for_region = {k: v for k, v in priors_for_region.items() if k in DEFAULT_REGION_PRIORS["India"][season]}
        if not priors_for_region:
            priors_for_region = DEFAULT_REGION_PRIORS["India"][season]
    return sorted([{"crop": crop, "score": score} for crop, score in priors_for_region.items()], key=lambda x: x["score"], reverse=True)


def get_crop_advice(crop, health_pct):
    rule = CROP_RULES.get(crop, CROP_RULES.get("Sugarcane", {}))
    health_label = "Good" if health_pct >= 70 else "Moderate" if health_pct >= 45 else "Poor"
    return {
        "health_label": health_label,
        "water": rule.get("water", "Water as needed"),
        "fertilizer": rule.get("fertilizer", "Balanced NPK application"),
        "pest_warning": rule.get("pest", "Monitor for pests"),
        "harvest": f"{rule.get('harvest_days', 180)} days remaining"
    }


def fuse_predictions(lat, lon, season, image_result=None):
    geo_scores = geo_crop_scores(lat, lon, season)
    geo_top = geo_scores[0]
    image_crop = None
    image_confidence = 0.0

    if image_result is not None:
        image_crop = image_result.get("crop")
        image_confidence = min(max(image_result.get("confidence", 0.0) / 100.0, 0.0), 1.0)

    if image_result is None or image_confidence < 0.25:
        selected_crop = geo_top["crop"]
        final_confidence = geo_top["score"] * 100
    else:
        image_weight = 0.6 if image_confidence >= 0.5 else 0.4
        geo_weight = 1.0 - image_weight
        scores = {geo_top["crop"]: geo_top["score"] * geo_weight}

        if image_crop:
            scores.setdefault(image_crop, 0.0)
            scores[image_crop] += image_confidence * image_weight

        for geo_item in geo_scores[1:3]:
            scores.setdefault(geo_item["crop"], 0.0)
            scores[geo_item["crop"]] += geo_item["score"] * geo_weight * 0.5

        selected_crop = max(scores, key=scores.get)
        final_confidence = min(scores[selected_crop] * 100, 99.9 if image_confidence < 0.5 else 100.0)

        if selected_crop == image_crop and image_confidence < 0.5:
            final_confidence = max(final_confidence, geo_top["score"] * 100)

    advice = get_crop_advice(selected_crop, int(final_confidence))
    probable_diseases = DISEASE_MAP.get(selected_crop, [])
    if advice["health_label"] == "Good":
        probable_diseases = probable_diseases[:1]

    return {
        "crop_name": selected_crop,
        "confidence": round(final_confidence, 1),
        "health": advice["health_label"],
        "possible_diseases": probable_diseases,
        "recommendations": {
            "irrigation": advice["water"],
            "fertilizer": advice["fertilizer"],
            "pest_warning": advice["pest_warning"]
        },
        "geo_region": detect_region(lat, lon),
        "season": season,
        "geo_top_candidates": [item["crop"] for item in geo_scores[:2]]
    }


def infer_crop(lat, lon, date_str=None, image_file=None):
    try:
        lat = float(lat)
        lon = float(lon)
    except (TypeError, ValueError):
        lat, lon = 19.9975, 74.7381

    if date_str is None:
        date_str = datetime.now().isoformat()

    season = season_from_date(date_str)
    image_result = None
    if image_file is not None:
        image_result = predict_from_photo(image_file)

    return fuse_predictions(lat, lon, season, image_result=image_result)
