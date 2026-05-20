"""fields uploads analysis_results

Revision ID: 20260518_000003
Revises: 20260516_000002
Create Date: 2026-05-18 10:00:00
"""

from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geometry
from sqlalchemy.dialects import postgresql


revision = "20260518_000003"
down_revision = "20260516_000002"
branch_labels = None
depends_on = None


soil_type = sa.Enum("loam", "clay", "sandy", "silt", "peat", "chalk", name="soil_type")
irrigation_type = sa.Enum("drip", "sprinkler", "flood", "rain_fed", name="irrigation_type")
upload_kind = sa.Enum("image", "zip_dataset", name="upload_kind")
upload_status = sa.Enum("pending", "queued", "processing", "completed", "failed", name="upload_status")
analysis_type = sa.Enum(
    "photogrammetry",
    "disease",
    "nutrient",
    "vegetation",
    "yield",
    "full",
    name="analysis_type",
)
analysis_status = sa.Enum("pending", "running", "completed", "failed", name="analysis_status")


def upgrade() -> None:
    soil_type.create(op.get_bind(), checkfirst=True)
    irrigation_type.create(op.get_bind(), checkfirst=True)
    upload_kind.create(op.get_bind(), checkfirst=True)
    upload_status.create(op.get_bind(), checkfirst=True)
    analysis_type.create(op.get_bind(), checkfirst=True)
    analysis_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "fields",
        sa.Column("user_id", postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("crop_type", sa.String(length=80), nullable=False),
        sa.Column("area_hectares", sa.Float(), nullable=False),
        sa.Column("soil_type", soil_type, nullable=False),
        sa.Column("irrigation_type", irrigation_type, nullable=False),
        sa.Column("sowing_date", sa.Date(), nullable=True),
        sa.Column("harvest_date", sa.Date(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("boundary", Geometry(geometry_type="POLYGON", srid=4326), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_fields_user_id_users"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_fields")),
    )
    op.create_index("ix_fields_user_id_name", "fields", ["user_id", "name"], unique=False)

    op.create_table(
        "uploads",
        sa.Column("user_id", postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column("field_id", postgresql.UUID(as_uuid=False), nullable=True),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("stored_path", sa.String(length=512), nullable=False),
        sa.Column("mime_type", sa.String(length=120), nullable=False),
        sa.Column("file_size_bytes", sa.Integer(), nullable=False),
        sa.Column("kind", upload_kind, nullable=False),
        sa.Column("status", upload_status, nullable=False, server_default="pending"),
        sa.Column("thumbnail_path", sa.String(length=512), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_uploads_user_id_users"), ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["field_id"], ["fields.id"], name=op.f("fk_uploads_field_id_fields"), ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_uploads")),
    )
    op.create_index("ix_uploads_user_id_status", "uploads", ["user_id", "status"], unique=False)
    op.create_index("ix_uploads_field_id", "uploads", ["field_id"], unique=False)

    op.create_table(
        "analysis_results",
        sa.Column("upload_id", postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column("analysis_type", analysis_type, nullable=False),
        sa.Column("status", analysis_status, nullable=False, server_default="pending"),
        sa.Column("celery_task_id", sa.String(length=64), nullable=True),
        sa.Column("result_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("artifact_paths", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["upload_id"],
            ["uploads.id"],
            name=op.f("fk_analysis_results_upload_id_uploads"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_analysis_results")),
    )
    op.create_index(
        "ix_analysis_results_upload_id_type",
        "analysis_results",
        ["upload_id", "analysis_type"],
        unique=False,
    )
    op.create_index("ix_analysis_results_status", "analysis_results", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_analysis_results_status", table_name="analysis_results")
    op.drop_index("ix_analysis_results_upload_id_type", table_name="analysis_results")
    op.drop_table("analysis_results")
    op.drop_index("ix_uploads_field_id", table_name="uploads")
    op.drop_index("ix_uploads_user_id_status", table_name="uploads")
    op.drop_table("uploads")
    op.drop_index("ix_fields_user_id_name", table_name="fields")
    op.drop_table("fields")
    analysis_status.drop(op.get_bind(), checkfirst=True)
    analysis_type.drop(op.get_bind(), checkfirst=True)
    upload_status.drop(op.get_bind(), checkfirst=True)
    upload_kind.drop(op.get_bind(), checkfirst=True)
    irrigation_type.drop(op.get_bind(), checkfirst=True)
    soil_type.drop(op.get_bind(), checkfirst=True)
