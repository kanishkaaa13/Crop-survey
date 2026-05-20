# AgroVision Foundation Overview

## Why this layer exists

The original repository contains a prototype crop survey application. The new foundation adds a production-ready architecture without deleting or rewriting the prototype. This lets you keep existing experimentation while building a scalable SaaS platform in parallel.

## Where the new files live

- `backend/` contains the FastAPI application, database integration, service layer, repositories, workers, and migrations.
- `frontend/` contains the Next.js application, strict TypeScript configuration, app router structure, and auth UI foundation.
- `scripts/` contains Windows PowerShell helpers for local setup.
- `docs/` contains architecture and setup guidance for Windows 11.
- `datasets/`, `uploads/`, and `exports/` are prepared for future runtime and generated assets.

## What was added in phase one

- root environment template
- backend runtime and dependency setup
- PostgreSQL/Alembic foundation
- auth models, repositories, services, and endpoints
- frontend shell and auth integration scaffolding
- Windows-first setup documentation
