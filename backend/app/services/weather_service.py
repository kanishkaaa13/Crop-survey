from datetime import datetime, timedelta

import httpx
from fastapi import HTTPException, status

from app.core.config import get_settings
from app.schemas.weather import WeatherForecastPoint, WeatherResponse


class WeatherService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.api_key = self.settings.openweather_api_key
        self.base_url = "https://api.openweathermap.org/data/2.5"

    async def get_weather(self, lat: float, lng: float) -> WeatherResponse:
        if not self.api_key:
            return self._mock_weather(lat, lng)

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                current = await client.get(
                    f"{self.base_url}/weather",
                    params={
                        "lat": lat,
                        "lon": lng,
                        "appid": self.api_key,
                        "units": "metric",
                    },
                )
                current.raise_for_status()
                current_data = current.json()

                forecast = await client.get(
                    f"{self.base_url}/forecast",
                    params={
                        "lat": lat,
                        "lon": lng,
                        "appid": self.api_key,
                        "units": "metric",
                    },
                )
                forecast.raise_for_status()
                forecast_data = forecast.json()

            return WeatherResponse(
                latitude=lat,
                longitude=lng,
                temperature_c=float(current_data["main"]["temp"]),
                humidity=int(current_data["main"]["humidity"]),
                rainfall_mm=float(
                    current_data.get("rain", {}).get("1h", current_data.get("rain", {}).get("3h", 0.0))
                ),
                description=str(current_data["weather"][0]["description"]).capitalize(),
                forecast=self._build_forecast(forecast_data),
            )
        except (httpx.HTTPError, KeyError, ValueError):
            return self._mock_weather(lat, lng)

    def _build_forecast(self, forecast_data: dict) -> list[WeatherForecastPoint]:
        points: list[WeatherForecastPoint] = []
        for item in forecast_data.get("list", [])[:6]:
            timestamp = datetime.fromtimestamp(item["dt"])
            points.append(
                WeatherForecastPoint(
                    timestamp=timestamp,
                    temperature_c=float(item["main"]["temp"]),
                    humidity=int(item["main"]["humidity"]),
                    rainfall_mm=float(item.get("rain", {}).get("3h", 0.0)),
                    description=str(item["weather"][0]["description"]).capitalize(),
                )
            )
        if not points:
            points = self._mock_forecast(datetime.utcnow())
        return points

    def _mock_weather(self, lat: float, lng: float) -> WeatherResponse:
        now = datetime.utcnow()
        forecast = self._mock_forecast(now)

        return WeatherResponse(
            latitude=lat,
            longitude=lng,
            temperature_c=25.0,
            humidity=62,
            rainfall_mm=0.0,
            description="Clear skies (mock)",
            forecast=forecast,
        )

    def _mock_forecast(self, start: datetime) -> list[WeatherForecastPoint]:
        return [
            WeatherForecastPoint(
                timestamp=start + timedelta(hours=i * 3),
                temperature_c=25.0 + i * 0.5,
                humidity=60,
                rainfall_mm=0.0,
                description="Light clouds",
            )
            for i in range(1, 6)
        ]
