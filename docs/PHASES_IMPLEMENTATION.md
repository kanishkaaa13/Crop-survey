# AgroVision — Phase Directory Map & Implementation Guide

Windows 11 + PowerShell only. No Docker.

---

## Phase 1 — Backend & Auth Foundation (DONE)

```
backend/app/core/config.py
backend/app/core/database.py
backend/app/core/security.py
backend/app/models/user.py
backend/app/models/refresh_token.py
backend/app/models/password_reset_token.py
backend/app/schemas/auth.py
backend/app/schemas/user.py
backend/app/services/auth_service.py
backend/app/api/v1/endpoints/auth.py
backend/alembic/versions/20260516_000001_initial_auth_foundation.py
frontend/                         # Next.js shell + NextAuth
.env.example
backend/requirements.txt
```

**Run:**
```powershell
.\scripts\setup_backend.ps1
.\scripts\setup_postgres.ps1
Set-Location .\backend
..\.venv\Scripts\python.exe -m alembic upgrade head
```

---

## Phase 2 — Celery Workers & AI/ML Pipelines (DONE)

```
backend/app/workers/
├── celery_app.py          # Windows solo pool configuration
├── tasks.py               # Async analysis orchestration
├── db_sync.py             # Sync SQLAlchemy for Celery
└── analysis_store.py      # Upload/analysis DB updates

backend/app/core/paths.py
backend/app/models/field.py
backend/app/models/upload.py
backend/app/models/analysis_result.py
backend/app/services/job_dispatcher.py
backend/app/api/v1/endpoints/analysis_jobs.py
backend/alembic/versions/20260518_000003_fields_uploads_analysis.py
backend/requirements-ml.txt

ai_models/
├── core/paths.py
├── photogrammetry/pipeline.py
├── disease_detection/detector.py
├── disease_detection/train.py
├── nutrient_analysis/analyzer.py
├── vegetation/indices.py
├── yield_prediction/predictor.py
└── yield_prediction/train_yield_model.py

scripts/setup_ml.ps1
scripts/run_celery_worker.ps1
```

**Run:**
```powershell
.\scripts\setup_ml.ps1
Set-Location .\backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m ai_models.yield_prediction.train_yield_model
```

**Terminal A — API:**
```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend
```

**Terminal B — Redis:** start Memurai or Redis for Windows.

**Terminal C — Celery worker:**
```powershell
.\scripts\run_celery_worker.ps1
```

**Enqueue analysis (after an upload row exists):**
```http
POST /api/v1/analysis-jobs/enqueue
Authorization: Bearer <access_token>
{
  "upload_id": "<uuid>",
  "job_type": "full"
}
```

---

## Phase 3 — Field Management & Upload APIs (NEXT)

```
backend/app/api/v1/endpoints/fields.py
backend/app/api/v1/endpoints/uploads.py
backend/app/services/field_service.py
backend/app/services/upload_service.py
backend/app/repositories/field_repository.py
backend/app/repositories/upload_repository.py
backend/app/schemas/fields.py
backend/app/schemas/uploads.py

frontend/app/dashboard/fields/
frontend/components/fields/
frontend/services/field-service.ts
frontend/components/uploads/upload-dropzone.tsx
```

**Implementation steps:**
1. CRUD fields with PostGIS polygon storage.
2. Multipart upload endpoint writing into `uploads/<user_id>/`.
3. Thumbnail generation via OpenCV in upload service.
4. On successful upload, call `JobDispatcher.enqueue(..., FULL)`.

---

## Phase 4 — Weather, Advisory, Notifications (NEXT)

```
backend/app/services/weather.py
backend/app/services/advisory.py
backend/app/api/v1/endpoints/weather.py
backend/app/api/v1/endpoints/advisories.py
backend/app/models/weather_data.py
backend/app/models/advisory.py
backend/app/models/notification.py

frontend/app/dashboard/weather/
frontend/app/dashboard/advisories/
frontend/components/advisory/advisory-panel.tsx
```

**Implementation steps:**
1. OpenWeather client with 7-day cache in PostgreSQL.
2. Groq/OpenAI advisory prompts with Hindi/Marathi/English templates.
3. Celery beat task for weather refresh (Windows: `celery beat` with solo pool).

---

## Phase 5 — Analytics Dashboard & 3D Viewer (NEXT)

```
frontend/app/dashboard/analytics/
frontend/components/charts/
frontend/components/three/point-cloud-viewer.tsx
frontend/components/three/mesh-viewer.tsx
frontend/lib/mapbox/field-map.tsx

backend/app/api/v1/endpoints/analytics.py
```

**Dependencies to add in frontend:**
`three`, `@react-three/fiber`, `@react-three/drei`, `mapbox-gl`, `recharts`

---

## Phase 6 — Export System (NEXT)

```
backend/app/services/export_service.py
backend/app/workers/tasks.py              # add export_report_task
backend/app/utils/pdf_builder.py
backend/app/utils/geojson_exporter.py

exports/<user_id>/<report_id>/report.pdf
```

---

## Phase 7 — Training Pipelines & MLOps (NEXT)

```
ai_models/disease_detection/train.py
datasets/raw/disease/data.yaml
datasets/processed/
scripts/train_all_models.ps1
```

---

## Phase 8 — Hardening & Production Readiness (NEXT)

```
backend/app/middleware/rate_limit.py      # exists
backend/app/middleware/csrf.py
backend/app/core/redis_client.py
docs/SECURITY.md
scripts/run_all.ps1
```

---

## End-to-end Phase 2 test without upload API

1. Insert a row into `uploads` pointing `stored_path` to a real image under `uploads/`.
2. Call `POST /api/v1/analysis-jobs/enqueue` with that `upload_id`.
3. Inspect `analysis_results` and artifacts under `ai_models/artifacts/<upload_id>/`.

---

## Artifact output layout

```
ai_models/artifacts/<upload_id>/
├── photogrammetry/
│   ├── sparse_cloud.ply
│   ├── dense_cloud.ply
│   ├── mesh.obj
│   └── orthomosaic.png
├── disease/disease_annotated.jpg
├── nutrient/nutrient_heatmap.png
├── vegetation/vegetation_overlay.png
└── yield/yield_prediction.json
```
