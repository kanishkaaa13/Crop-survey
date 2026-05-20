from enum import Enum as PyEnum
from uuid import uuid4

from sqlalchemy import Boolean, Column, Enum, String
from sqlalchemy.dialects.postgresql import UUID

from db.base import Base, TimestampMixin


class Role(PyEnum):
    FARMER = "FARMER"
    AGRONOMIST = "AGRONOMIST"
    ADMIN = "ADMIN"


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, unique=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(Role, native_enum=False), nullable=False, default=Role.FARMER)
    is_active = Column(Boolean, nullable=False, default=True)
