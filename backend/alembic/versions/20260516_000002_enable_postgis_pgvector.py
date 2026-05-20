"""enable postgis and pgvector

Revision ID: 20260516_000002
Revises: 20260516_000001
Create Date: 2026-05-16 20:00:00
"""

from alembic import op


revision = "20260516_000002"
down_revision = "20260516_000001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    # op.execute("CREATE EXTENSION IF NOT EXISTS vector")  # install pgvector first if needed


def downgrade() -> None:
    op.execute("DROP EXTENSION IF EXISTS vector")
    op.execute("DROP EXTENSION IF EXISTS postgis")
