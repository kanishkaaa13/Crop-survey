from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WeatherForecastPoint(BaseModel):
    timestamp: datetime
    temperature_c: float
    humidity: int
    rainfall_mm: float
    description: str


class WeatherResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    latitude: float
    longitude: float
    temperature_c: float
    humidity: int
    rainfall_mm: float
    description: str
    forecast: list[WeatherForecastPoint]
