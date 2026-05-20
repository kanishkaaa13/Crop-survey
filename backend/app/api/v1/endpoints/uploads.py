from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from fastapi.params import Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db_session
from app.schemas.uploads import UploadCreateResponse, UploadResponse
from app.schemas.user import UserResponse
from app.services.upload_service import UploadService

router = APIRouter()


@router.post("/", response_model=UploadCreateResponse, status_code=status.HTTP_201_CREATED, tags=["uploads"])
async def create_upload(
    file: UploadFile = File(...),
    field_id: Annotated[str | None, Form()] = None,
    current_user: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> UploadCreateResponse:
    service = UploadService(session, current_user.id)
    return await service.create_upload(file, field_id)


@router.get("/", response_model=list[UploadResponse], tags=["uploads"])
async def list_uploads(
    field_id: Annotated[str | None, Query()] = None,
    current_user: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[UploadResponse]:
    service = UploadService(session, current_user.id)
    return await service.list_uploads(field_id)


@router.get("/{upload_id}", response_model=UploadResponse, tags=["uploads"])
async def get_upload(
    upload_id: str,
    current_user: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> UploadResponse:
    service = UploadService(session, current_user.id)
    return await service.get_upload(upload_id)
