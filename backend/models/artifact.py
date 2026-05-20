import uuid

from sqlalchemy import Column, JSON, String
from sqlalchemy.dialects.postgresql import UUID

from db.base import Base, TimestampMixin


class Artifact(TimestampMixin, Base):
    __tablename__ = "artifacts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True, nullable=False)
    task_id = Column(String(255), nullable=False, index=True)
    upload_id = Column(String(255), nullable=False, index=True)
    artifact_type = Column(String(100), nullable=False)
    file_path = Column(String(1024), nullable=False)
    metadata = Column(JSON, nullable=False, default={})
