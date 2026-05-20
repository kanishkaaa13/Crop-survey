from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class ExifGPS(BaseModel):
    latitude: float
    longitude: float


class UploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    original_filename: str
    mime_type: str
    file_size_bytes: int
    stored_path: str
    field_id: str | None
    status: Literal["pending", "processing", "done", "error"]
    thumbnail_path: str | None = None
    exif_gps: ExifGPS | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime


class UploadCreateResponse(UploadResponse):
    pass
