from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class GeoJSONPolygon(BaseModel):
    type: Literal["Polygon"]
    coordinates: list[list[list[float]]]


class FieldProperties(BaseModel):
    name: str
    crop_type: str
    area_hectares: float
    soil_type: str
    irrigation_type: str
    owner_id: str
    created_at: datetime
    updated_at: datetime


class FieldFeatureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    type: Literal["Feature"]
    id: str
    geometry: GeoJSONPolygon | None
    properties: FieldProperties


class FieldFeatureCollectionResponse(BaseModel):
    type: Literal["FeatureCollection"]
    features: list[FieldFeatureResponse]


class FieldCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    crop_type: str = Field(min_length=2, max_length=80)
    area_hectares: float = Field(gt=0)
    soil_type: str = Field(min_length=3)
    irrigation_type: str = Field(min_length=3)
    boundary: GeoJSONPolygon
