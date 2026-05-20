import enum
from datetime import date

from geoalchemy2 import Geometry
from sqlalchemy import Date, Enum, Float, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class SoilType(str, enum.Enum):
    LOAM = "loam"
    CLAY = "clay"
    SANDY = "sandy"
    SILT = "silt"
    PEAT = "peat"
    CHALK = "chalk"


class IrrigationType(str, enum.Enum):
    DRIP = "drip"
    SPRINKLER = "sprinkler"
    FLOOD = "flood"
    RAIN_FED = "rain_fed"


class Field(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "fields"
    __table_args__ = (Index("ix_fields_user_id_name", "user_id", "name"),)

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    crop_type: Mapped[str] = mapped_column(String(80), nullable=False)
    area_hectares: Mapped[float] = mapped_column(Float, nullable=False)
    soil_type: Mapped[SoilType] = mapped_column(Enum(SoilType, name="soil_type"), nullable=False)
    irrigation_type: Mapped[IrrigationType] = mapped_column(Enum(IrrigationType, name="irrigation_type"), nullable=False)
    sowing_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    harvest_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    boundary = mapped_column(Geometry(geometry_type="POLYGON", srid=4326), nullable=True)

    uploads = relationship("Upload", back_populates="field", cascade="all, delete-orphan")
