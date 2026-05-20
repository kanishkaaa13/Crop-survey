import json
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.field import Field, SoilType
from app.repositories.field_repository import FieldRepository
from app.schemas.fields import FieldCreateRequest, FieldFeatureCollectionResponse, FieldFeatureResponse


class FieldService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = FieldRepository(session)

    async def list_fields(self, owner_id: str) -> FieldFeatureCollectionResponse:
        stmt = select(Field, func.ST_AsGeoJSON(Field.boundary).label("boundary_geojson")).where(
            Field.user_id == owner_id
        )
        result = await self.session.execute(stmt)
        features = [self._build_feature(field, boundary_geojson) for field, boundary_geojson in result.all()]
        return FieldFeatureCollectionResponse(type="FeatureCollection", features=features)

    async def get_field(self, owner_id: str, field_id: str) -> FieldFeatureResponse:
        field = await self.repository.get_by_id(field_id)
        if field is None or field.user_id != owner_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Field not found.")
        geometry = await self._load_boundary_geojson(field)
        return self._build_feature(field, geometry)

    async def create_field(self, owner_id: str, payload: FieldCreateRequest) -> FieldFeatureResponse:
        if payload.boundary.type != "Polygon":
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Boundary must be a GeoJSON Polygon.")

        field = Field(
            user_id=owner_id,
            name=payload.name,
            crop_type=payload.crop_type,
            area_hectares=payload.area_hectares,
            soil_type=SoilType(payload.soil_type),
            irrigation_type=payload.irrigation_type,
            boundary=func.ST_SetSRID(func.ST_GeomFromGeoJSON(json.dumps(payload.boundary.model_dump())), 4326),
        )
        created = await self.repository.create(field)
        await self.session.commit()
        geometry = await self._load_boundary_geojson(created)
        return self._build_feature(created, geometry)

    async def update_field(self, owner_id: str, field_id: str, payload: FieldCreateRequest) -> FieldFeatureResponse:
        field = await self.repository.get_by_id(field_id)
        if field is None or field.user_id != owner_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Field not found.")

        update_data: dict[str, Any] = {
            "name": payload.name,
            "crop_type": payload.crop_type,
            "area_hectares": payload.area_hectares,
            "soil_type": SoilType(payload.soil_type),
            "irrigation_type": payload.irrigation_type,
        }
        if payload.boundary is not None:
            update_data["boundary"] = func.ST_SetSRID(func.ST_GeomFromGeoJSON(json.dumps(payload.boundary.model_dump())), 4326)

        updated = await self.repository.update(field, **update_data)
        await self.session.commit()
        geometry = await self._load_boundary_geojson(updated)
        return self._build_feature(updated, geometry)

    async def delete_field(self, owner_id: str, field_id: str) -> None:
        field = await self.repository.get_by_id(field_id)
        if field is None or field.user_id != owner_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Field not found.")
        await self.repository.delete(field)
        await self.session.commit()

    async def _load_boundary_geojson(self, field: Field) -> dict | None:
        stmt = select(func.ST_AsGeoJSON(Field.boundary).label("boundary_geojson")).where(Field.id == field.id)
        result = await self.session.execute(stmt)
        row = result.one_or_none()
        if row is None or row.boundary_geojson is None:
            return None
        return json.loads(row.boundary_geojson)

    def _build_feature(self, field: Field, geometry: dict | None) -> FieldFeatureResponse:
        return FieldFeatureResponse(
            type="Feature",
            id=field.id,
            geometry=geometry,
            properties={
                "name": field.name,
                "crop_type": field.crop_type,
                "area_hectares": field.area_hectares,
                "soil_type": field.soil_type.value,
                "irrigation_type": field.irrigation_type.value,
                "owner_id": field.user_id,
                "created_at": field.created_at,
                "updated_at": field.updated_at,
            },
        )
