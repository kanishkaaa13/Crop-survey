# AgroVision Windows 11 Setup

## 1. Prerequisites

Install these on Windows 11:

- Python 3.11 or newer
- Node.js 20 or newer
- PostgreSQL 16 with StackBuilder support for PostGIS
- Redis for Windows or a Redis-compatible local service such as Memurai
- VS Code

## 2. Folder layout

Repository root:

`C:\Users\Kanishka\Desktop\GeoCrop-Survey`

Key application folders:

- `backend\` for FastAPI, SQLAlchemy, Alembic, and Celery
- `frontend\` for Next.js 15, React 19, and auth UI
- `scripts\` for Windows PowerShell setup helpers
- `docs\` for architecture and setup notes

## 3. Backend environment

Open PowerShell in the repo root and run:

```powershell
.\scripts\setup_backend.ps1
```

Then edit:

`backend\.env`

Minimum variables to review:

- `BACKEND_SECRET_KEY`
- `BACKEND_DATABASE_URL`
- `BACKEND_SYNC_DATABASE_URL`
- `BACKEND_REDIS_URL`

## 4. PostgreSQL and extensions

Option A — PowerShell helper:

```powershell
.\scripts\setup_postgres.ps1
```

If PostgreSQL is installed in a non-default folder, pass your bin path:

```powershell
.\scripts\setup_postgres.ps1 -PostgresBin "C:\Program Files\PostgreSQL\16\bin"
```

Option B — manual `psql`:

```sql
CREATE DATABASE agrovision;
\c agrovision
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS vector;
```

If pgvector is not installed yet, install the Windows build for your PostgreSQL version first, then rerun `CREATE EXTENSION vector`.

## 5. Apply migrations

```powershell
Set-Location .\backend
..\.venv\Scripts\python.exe -m alembic upgrade head
```

## 6. Run the backend

From the repo root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend
```

API docs:

[http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)

## 7. Frontend environment

Open another PowerShell window and run:

```powershell
.\scripts\setup_frontend.ps1
```

Create:

`frontend\.env.local`

Recommended contents:

```env
NEXT_PUBLIC_APP_NAME=AgroVision
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=change-this-too
```

## 8. Run the frontend

```powershell
Set-Location .\frontend
npm run dev
```

Open:

[http://localhost:3000](http://localhost:3000)

## 9. ML dependencies (Phase 2)

```powershell
.\scripts\setup_ml.ps1
Set-Location .\backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m ai_models.yield_prediction.train_yield_model
```

## 10. Redis and Celery worker (Phase 2)

Start your local Redis-compatible service.

Then launch the Windows-compatible worker:

```powershell
.\scripts\run_celery_worker.ps1
```

The worker uses `--pool solo` because prefork is not supported on Windows.

## 11. Phase-one auth endpoints

- `POST /api/v1/auth/signup`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/me`
- `POST /api/v1/auth/forgot-password`
- `POST /api/v1/auth/reset-password`
