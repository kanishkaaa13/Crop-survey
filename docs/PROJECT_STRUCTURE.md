# AgroVision Project Structure

Repository root: `C:\Users\Kanishka\Desktop\GeoCrop-Survey`

## Top-level layout

| Path | Purpose |
|------|---------|
| `backend/` | FastAPI application, SQLAlchemy models, Alembic migrations, Celery workers |
| `frontend/` | Next.js 15 App Router UI, auth pages, dashboard shell |
| `ai_models/` | Trained weights and inference artifacts (future ML modules) |
| `datasets/raw/` | Source training and evaluation datasets |
| `datasets/processed/` | Cleaned dataset exports for ML pipelines |
| `uploads/` | Runtime user uploads (images, ZIP datasets, photogrammetry inputs) |
| `exports/` | Generated PDF, CSV, and GeoJSON reports |
| `scripts/` | Windows PowerShell setup helpers |
| `docs/` | Architecture and Windows setup guides |
| `.env.example` | Root environment template copied into `backend/.env` |

The original prototype files (`app.py`, `pages/`, `src/`) remain untouched so existing experiments continue to work.

## Backend layout

```
backend/
├── alembic/                 # Migration environment and version files
├── app/
│   ├── api/                 # API routers and shared dependencies
│   ├── core/                # Settings, database engine, security helpers
│   ├── middleware/          # Cross-cutting HTTP middleware
│   ├── models/              # SQLAlchemy ORM entities
│   ├── repositories/        # Data access layer
│   ├── schemas/             # Pydantic request/response models
│   ├── services/            # Business logic (auth, users, future domains)
│   ├── utils/               # Shared helpers
│   ├── workers/             # Celery application bootstrap
│   └── main.py              # FastAPI entrypoint
└── requirements.txt
```

## Frontend layout

```
frontend/
├── app/                     # App Router routes
│   ├── (auth)/              # Login and signup pages
│   ├── dashboard/           # Protected farmer workspace
│   └── api/auth/            # NextAuth route handler
├── components/              # UI and layout components
├── hooks/                   # Client hooks
├── lib/                     # API client, auth config, env helpers
├── services/                # Frontend service wrappers
├── store/                   # Zustand stores
└── types/                   # Shared TypeScript contracts
```

## Phase-one scope

Phase one intentionally includes only:

- folder scaffolding
- backend bootstrap
- frontend bootstrap
- PostgreSQL + Alembic foundation
- environment templates
- JWT auth with refresh tokens and password reset hooks

Feature modules such as fields, uploads, photogrammetry, and ML inference are added in later phases.
