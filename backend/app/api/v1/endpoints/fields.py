from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db_session
from app.schemas.fields import FieldCreateRequest, FieldFeatureCollectionResponse, FieldFeatureResponse
from app.schemas.user import UserResponse
from app.services.field_service import FieldService

router = APIRouter()


@router.get("/", response_model=FieldFeatureCollectionResponse, tags=["fields"])
async def list_fields(
    current_user: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> FieldFeatureCollectionResponse:
    service = FieldService(session)
    return await service.list_fields(current_user.id)


@router.post("/", response_model=FieldFeatureResponse, status_code=status.HTTP_201_CREATED, tags=["fields"])
async def create_field(
    payload: FieldCreateRequest,
    current_user: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> FieldFeatureResponse:
    service = FieldService(session)
    return await service.create_field(current_user.id, payload)


@router.get("/{field_id}", response_model=FieldFeatureResponse, tags=["fields"])
async def get_field(
    field_id: str = Path(..., min_length=36, max_length=36),
    current_user: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> FieldFeatureResponse:
    service = FieldService(session)
    return await service.get_field(current_user.id, field_id)


@router.put("/{field_id}", response_model=FieldFeatureResponse, tags=["fields"])
async def update_field(
    field_id: str = Path(..., min_length=36, max_length=36),
    payload: FieldCreateRequest = Depends(),
    current_user: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> FieldFeatureResponse:
    service = FieldService(session)
    return await service.update_field(current_user.id, field_id, payload)


@router.delete("/{field_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["fields"])
async def delete_field(
    field_id: str = Path(..., min_length=36, max_length=36),
    current_user: UserResponse = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    service = FieldService(session)
    await service.delete_field(current_user.id, field_id)
