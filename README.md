# AgroVision / GeoCrop-Survey

This repository now contains two layers:

1. The original prototype application that already existed in the repo.
2. A new production-oriented foundation for AgroVision under `backend/` and `frontend/`.

The first implementation phase added:

- production folder structure
- FastAPI backend foundation
- PostgreSQL/PostGIS/pgvector-ready SQLAlchemy setup
- Alembic migration foundation
- JWT authentication foundation with refresh tokens
- Next.js 15 frontend foundation
- NextAuth credentials integration
- Windows 11 setup documentation and PowerShell bootstrap scripts

Phase 2 adds:

- Celery workers (`solo` pool for Windows 11)
- Real OpenCV/Open3D photogrammetry, disease, nutrient, vegetation, and XGBoost yield pipelines under `ai_models/`
- Analysis job enqueue API and artifact storage

Start with [docs/SETUP_WINDOWS.md](docs/SETUP_WINDOWS.md) and [docs/PHASES_IMPLEMENTATION.md](docs/PHASES_IMPLEMENTATION.md).
