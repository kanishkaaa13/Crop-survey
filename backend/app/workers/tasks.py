from __future__ import annotations

import traceback
from dataclasses import asdict, is_dataclass
from pathlib import Path

from app.core.paths import ARTIFACTS_ROOT, REPO_ROOT
from app.models.analysis_result import AnalysisType
from app.models.upload import UploadKind, UploadStatus
from app.workers.analysis_store import AnalysisStore
from app.workers.celery_app import celery_app
from app.workers.db_sync import get_sync_session

from ai_models.disease_detection.detector import DiseaseDetector
from ai_models.nutrient_analysis.analyzer import NutrientAnalyzer
from ai_models.photogrammetry.pipeline import PhotogrammetryPipeline
from ai_models.vegetation.indices import VegetationAnalyzer
from ai_models.yield_prediction.predictor import YieldPredictor


def _serialize(value):
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, list):
        return [_serialize(item) for item in value]
    if isinstance(value, dict):
        return {key: _serialize(item) for key, item in value.items()}
    return value


def _artifact_dir(upload_id: str, analysis_type: str) -> Path:
    path = ARTIFACTS_ROOT / upload_id / analysis_type
    path.mkdir(parents=True, exist_ok=True)
    return path


def _resolve_primary_image(upload_path: Path, kind: UploadKind) -> Path:
    if kind == UploadKind.IMAGE:
        return upload_path
    extracted = upload_path.parent / "worker_extract"
    if upload_path.suffix.lower() == ".zip":
        import zipfile

        extracted.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(upload_path, "r") as archive:
            archive.extractall(extracted)
    for suffix in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"):
        matches = sorted(extracted.rglob(f"*{suffix}"))
        if matches:
            return matches[0]
    raise FileNotFoundError(f"No supported image found for upload: {upload_path}")


@celery_app.task(bind=True, name="app.workers.tasks.run_photogrammetry_pipeline")
def run_photogrammetry_pipeline(self, upload_id: str) -> dict:
    with get_sync_session() as session:
        store = AnalysisStore(session)
        upload = store.get_upload(upload_id)
        if upload is None:
            raise ValueError(f"Upload not found: {upload_id}")

        analysis = store.get_or_create_analysis(upload_id, AnalysisType.PHOTOGRAMMETRY)
        store.mark_analysis_running(analysis, celery_task_id=self.request.id)
        store.set_upload_status(upload, UploadStatus.PROCESSING)
        session.flush()

        try:
            output_dir = _artifact_dir(upload_id, "photogrammetry")
            pipeline = PhotogrammetryPipeline(output_dir=output_dir)
            source = Path(upload.stored_path)
            if not source.is_absolute():
                source = REPO_ROOT / source
            result = pipeline.run(source)
            payload = _serialize(result)
            store.mark_analysis_completed(analysis, payload, artifact_paths=result.artifacts)
            return payload
        except Exception as exc:
            store.mark_analysis_failed(analysis, str(exc))
            store.set_upload_status(upload, UploadStatus.FAILED, error_message=str(exc))
            raise


@celery_app.task(bind=True, name="app.workers.tasks.run_disease_detection")
def run_disease_detection(self, upload_id: str) -> dict:
    return _run_single_image_analysis(
        upload_id=upload_id,
        analysis_type=AnalysisType.DISEASE,
        celery_task_id=self.request.id,
        runner=_execute_disease,
    )


@celery_app.task(bind=True, name="app.workers.tasks.run_nutrient_analysis")
def run_nutrient_analysis(self, upload_id: str) -> dict:
    return _run_single_image_analysis(
        upload_id=upload_id,
        analysis_type=AnalysisType.NUTRIENT,
        celery_task_id=self.request.id,
        runner=_execute_nutrient,
    )


@celery_app.task(bind=True, name="app.workers.tasks.run_vegetation_analysis")
def run_vegetation_analysis(self, upload_id: str) -> dict:
    return _run_single_image_analysis(
        upload_id=upload_id,
        analysis_type=AnalysisType.VEGETATION,
        celery_task_id=self.request.id,
        runner=_execute_vegetation,
    )


@celery_app.task(bind=True, name="app.workers.tasks.run_yield_prediction")
def run_yield_prediction(self, upload_id: str, vegetation_payload: dict | None = None) -> dict:
    with get_sync_session() as session:
        store = AnalysisStore(session)
        upload = store.get_upload(upload_id)
        if upload is None:
            raise ValueError(f"Upload not found: {upload_id}")

        analysis = store.get_or_create_analysis(upload_id, AnalysisType.YIELD)
        store.mark_analysis_running(analysis, celery_task_id=self.request.id)
        session.flush()

        try:
            if vegetation_payload is None:
                vegetation_analysis = store.get_or_create_analysis(upload_id, AnalysisType.VEGETATION)
                vegetation_payload = vegetation_analysis.result_payload or {}

            ndvi_mean = float(vegetation_payload.get("ndvi_mean", 0.45))
            canopy_coverage = float(vegetation_payload.get("canopy_coverage", 0.5))
            biomass_index = float(vegetation_payload.get("biomass_index", 0.4))
            health_score = float(max(0.0, min(1.0, ndvi_mean)))

            predictor = YieldPredictor()
            result = predictor.predict(
                ndvi_mean=ndvi_mean,
                canopy_coverage=canopy_coverage,
                biomass_index=biomass_index,
                health_score=health_score,
                rainfall_mm=85.0,
                temperature_c=29.0,
            )
            report_path = predictor.save_report(result, _artifact_dir(upload_id, "yield"))
            payload = _serialize(result)
            store.mark_analysis_completed(
                analysis,
                payload,
                artifact_paths={"report": report_path},
            )
            return payload
        except Exception as exc:
            store.mark_analysis_failed(analysis, str(exc))
            raise


@celery_app.task(bind=True, name="app.workers.tasks.run_full_analysis_pipeline")
def run_full_analysis_pipeline(self, upload_id: str) -> dict:
    summary: dict = {"upload_id": upload_id, "steps": {}}

    with get_sync_session() as session:
        store = AnalysisStore(session)
        upload = store.get_upload(upload_id)
        if upload is None:
            raise ValueError(f"Upload not found: {upload_id}")
        store.set_upload_status(upload, UploadStatus.PROCESSING)
        full_analysis = store.get_or_create_analysis(upload_id, AnalysisType.FULL)
        store.mark_analysis_running(full_analysis, celery_task_id=self.request.id)
        session.commit()

    try:
        if _should_run_photogrammetry(upload_id):
            summary["steps"]["photogrammetry"] = run_photogrammetry_pipeline(upload_id)
        else:
            summary["steps"]["photogrammetry"] = {"skipped": True, "reason": "Requires multi-image ZIP or folder."}

        summary["steps"]["disease"] = run_disease_detection(upload_id)
        summary["steps"]["nutrient"] = run_nutrient_analysis(upload_id)
        summary["steps"]["vegetation"] = run_vegetation_analysis(upload_id)
        summary["steps"]["yield"] = run_yield_prediction(
            upload_id,
            vegetation_payload=summary["steps"]["vegetation"],
        )

        with get_sync_session() as session:
            store = AnalysisStore(session)
            upload = store.get_upload(upload_id)
            if upload is not None:
                store.set_upload_status(upload, UploadStatus.COMPLETED)
            full_analysis = store.get_or_create_analysis(upload_id, AnalysisType.FULL)
            store.mark_analysis_completed(full_analysis, summary)
        return summary
    except Exception as exc:
        with get_sync_session() as session:
            store = AnalysisStore(session)
            upload = store.get_upload(upload_id)
            if upload is not None:
                store.set_upload_status(upload, UploadStatus.FAILED, error_message=str(exc))
            full_analysis = store.get_or_create_analysis(upload_id, AnalysisType.FULL)
            store.mark_analysis_failed(full_analysis, traceback.format_exc())
        raise


def _should_run_photogrammetry(upload_id: str) -> bool:
    with get_sync_session() as session:
        upload = AnalysisStore(session).get_upload(upload_id)
        if upload is None:
            return False
        path = Path(upload.stored_path)
        if not path.is_absolute():
            path = REPO_ROOT / path
        if upload.kind == UploadKind.ZIP_DATASET:
            return True
        return path.is_dir()


def _run_single_image_analysis(upload_id: str, analysis_type: AnalysisType, celery_task_id: str, runner) -> dict:
    with get_sync_session() as session:
        store = AnalysisStore(session)
        upload = store.get_upload(upload_id)
        if upload is None:
            raise ValueError(f"Upload not found: {upload_id}")

        analysis = store.get_or_create_analysis(upload_id, analysis_type)
        store.mark_analysis_running(analysis, celery_task_id=celery_task_id)
        session.flush()

        try:
            source = Path(upload.stored_path)
            if not source.is_absolute():
                source = REPO_ROOT / source
            image_path = _resolve_primary_image(source, upload.kind)
            payload = runner(upload_id, image_path)
            artifacts = payload.pop("artifacts", {})
            store.mark_analysis_completed(analysis, payload, artifact_paths=artifacts)
            return payload
        except Exception as exc:
            store.mark_analysis_failed(analysis, str(exc))
            raise


def _execute_disease(upload_id: str, image_path: Path) -> dict:
    output_dir = _artifact_dir(upload_id, "disease")
    result = DiseaseDetector().detect(image_path, output_dir)
    payload = _serialize(result)
    payload["artifacts"] = {"annotated": result.annotated_image_path}
    return payload


def _execute_nutrient(upload_id: str, image_path: Path) -> dict:
    output_dir = _artifact_dir(upload_id, "nutrient")
    result = NutrientAnalyzer().analyze(image_path, output_dir)
    payload = _serialize(result)
    payload["artifacts"] = {
        "heatmap": result.heatmap_path,
        "mask": result.mask_path,
    }
    return payload


def _execute_vegetation(upload_id: str, image_path: Path) -> dict:
    output_dir = _artifact_dir(upload_id, "vegetation")
    result = VegetationAnalyzer().analyze(image_path, output_dir)
    payload = _serialize(result)
    payload["artifacts"] = {
        "overlay": result.overlay_path,
        "indices_map": result.indices_map_path,
    }
    return payload

