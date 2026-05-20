import json
from pathlib import Path
from typing import Any

from fastapi import HTTPException, UploadFile, status
from PIL import ExifTags, Image
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.paths import REPO_ROOT, UPLOADS_ROOT
from app.models.field import Field
from app.models.upload import Upload, UploadKind, UploadStatus
from app.repositories.upload_repository import UploadRepository
from app.schemas.analysis_jobs import AnalysisJobType
from app.schemas.uploads import UploadCreateResponse, UploadResponse
from app.services.job_dispatcher import JobDispatcher


MAX_UPLOAD_BYTES = 50 * 1024 * 1024
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".zip"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff"}
ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/tiff",
    "application/zip",
    "application/x-zip-compressed",
}


class UploadService:
    def __init__(self, session: AsyncSession, owner_id: str) -> None:
        self.session = session
        self.owner_id = owner_id
        self.repository = UploadRepository(session)

    async def create_upload(self, file: UploadFile, field_id: str | None = None) -> UploadCreateResponse:
        content = await file.read()
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="File may not exceed 50MB.")

        extension = Path(file.filename).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS or file.content_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Unsupported file type.")

        field = None
        if field_id:
            field = await self.session.get(Field, field_id)
            if field is None or field.owner_id != self.owner_id:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Field not found.")

        target_dir = UPLOADS_ROOT / self.owner_id / (field_id or "unassigned")
        target_dir.mkdir(parents=True, exist_ok=True)
        stored_filename = f"{Path(file.filename).stem}_{file.filename}".replace(' ', '_')
        target_path = target_dir / stored_filename
        target_path.write_bytes(content)

        kind = UploadKind.IMAGE if extension in IMAGE_EXTENSIONS else UploadKind.ZIP_DATASET
        upload = Upload(
            user_id=self.owner_id,
            field_id=field_id,
            original_filename=file.filename,
            stored_path=str(target_path.relative_to(REPO_ROOT)),
            mime_type=file.content_type,
            file_size_bytes=len(content),
            kind=kind,
            status=UploadStatus.PENDING,
        )
        created = await self.repository.create(upload)

        thumbnail_path = None
        gps_data = None
        if kind == UploadKind.IMAGE:
            thumbnail_path = self._create_thumbnail(target_path, created.id)
            gps_data = self._extract_exif_gps(target_path)
            created.thumbnail_path = str(Path(thumbnail_path).relative_to(REPO_ROOT))

        await self.session.commit()

        dispatcher = JobDispatcher(self.session)
        await dispatcher.enqueue(created.id, AnalysisJobType.FULL)

        return UploadCreateResponse(
            id=created.id,
            original_filename=created.original_filename,
            mime_type=created.mime_type,
            file_size_bytes=created.file_size_bytes,
            stored_path=created.stored_path,
            field_id=created.field_id,
            status=self._map_status(created.status),
            thumbnail_path=created.thumbnail_path,
            exif_gps=gps_data,
            created_at=created.created_at,
            updated_at=created.updated_at,
        )

    async def list_uploads(self, field_id: str | None = None) -> list[UploadResponse]:
        uploads = await self.repository.list_by_owner(self.owner_id, field_id)
        return [self._to_response(upload) for upload in uploads]

    async def get_upload(self, upload_id: str) -> UploadResponse:
        upload = await self.repository.get_by_id(upload_id)
        if upload is None or upload.user_id != self.owner_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Upload not found.")
        return self._to_response(upload)

    def _create_thumbnail(self, source_path: Path, upload_id: str) -> Path:
        output_dir = UPLOADS_ROOT / self.owner_id / upload_id
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / "thumbnail.jpg"
        with Image.open(source_path) as image:
            image.thumbnail((300, 300))
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGB")
            image.save(output_path, format="JPEG", quality=78)
        return output_path

    def _extract_exif_gps(self, source_path: Path) -> dict[str, float] | None:
        try:
            with Image.open(source_path) as image:
                exif = image.getexif()
                if not exif:
                    return None
                gps_tag = next((k for k, v in ExifTags.TAGS.items() if v == "GPSInfo"), None)
                if gps_tag is None:
                    return None
                gps_info = exif.get(gps_tag)
                if not gps_info:
                    return None
                latitude = self._gps_to_decimal(gps_info.get(2), gps_info.get(1))
                longitude = self._gps_to_decimal(gps_info.get(4), gps_info.get(3))
                if latitude is None or longitude is None:
                    return None
                return {"latitude": latitude, "longitude": longitude}
        except Exception:
            return None

    def _gps_to_decimal(self, coords: tuple | None, ref: str | None) -> float | None:
        if coords is None or ref is None:
            return None
        degrees, minutes, seconds = [float(x) for x in coords]
        decimal = degrees + minutes / 60.0 + seconds / 3600.0
        if ref in ("S", "W"):
            decimal = -decimal
        return decimal

    def _to_response(self, upload: Upload) -> UploadResponse:
        return UploadResponse(
            id=upload.id,
            original_filename=upload.original_filename,
            mime_type=upload.mime_type,
            file_size_bytes=upload.file_size_bytes,
            stored_path=upload.stored_path,
            field_id=upload.field_id,
            status=self._map_status(upload.status),
            thumbnail_path=upload.thumbnail_path,
            error_message=upload.error_message,
            created_at=upload.created_at,
            updated_at=upload.updated_at,
        )

    def _map_status(self, status: UploadStatus) -> str:
        if status == UploadStatus.COMPLETED:
            return "done"
        if status == UploadStatus.FAILED:
            return "error"
        return status.value
