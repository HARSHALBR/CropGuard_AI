"""
CropGuard AI — Weather Service
Fetches current weather + forecast from OpenWeatherMap API.
Falls back to mock data if API is unavailable.
"""

import httpx
from datetime import datetime, timedelta

from config import settings
from api.schemas import WeatherResponse, CurrentWeather, ForecastDay


# ---------------------------------------------------------------------------
# Mock / Fallback weather data
# ---------------------------------------------------------------------------
def _get_mock_weather(location: str) -> WeatherResponse:
    """Return realistic mock weather data for demo/fallback."""
    today = datetime.now()
    return WeatherResponse(
        location=location,
        current=CurrentWeather(
            temperature=28.5,
            humidity=72,
            precipitation=0.0,
            wind_speed=12.3,
            cloud_cover=45,
            description="Partly Cloudy",
            icon="partly_cloudy",
        ),
        forecast=[
            ForecastDay(
                date=(today + timedelta(days=1)).strftime("%Y-%m-%d"),
                temp_high=32,
                temp_low=22,
                humidity=78,
                rain_probability=65,
                wind_speed=15,
                description="Rain likely",
            ),
            ForecastDay(
                date=(today + timedelta(days=2)).strftime("%Y-%m-%d"),
                temp_high=30,
                temp_low=21,
                humidity=80,
                rain_probability=70,
                wind_speed=10,
                description="Thunderstorms",
            ),
            ForecastDay(
                date=(today + timedelta(days=3)).strftime("%Y-%m-%d"),
                temp_high=29,
                temp_low=20,
                humidity=65,
                rain_probability=30,
                wind_speed=8,
                description="Partly Cloudy",
            ),
            ForecastDay(
                date=(today + timedelta(days=4)).strftime("%Y-%m-%d"),
                temp_high=31,
                temp_low=21,
                humidity=60,
                rain_probability=20,
                wind_speed=12,
                description="Clear",
            ),
            ForecastDay(
                date=(today + timedelta(days=5)).strftime("%Y-%m-%d"),
                temp_high=33,
                temp_low=23,
                humidity=55,
                rain_probability=15,
                wind_speed=9,
                description="Sunny",
            ),
        ],
        is_fallback=True,
    )



# ---------------------------------------------------------------------------
# Location parser — detects coordinates vs city name
# ---------------------------------------------------------------------------
def _parse_location(location: str) -> tuple[dict, str]:
    """
    Parse location string into OpenWeatherMap API params and display name.
    Returns ({"lat": ..., "lon": ...}, display_name) for coordinates, 
    or ({"q": ...}, "") for city names.
    """
    location = location.strip()
    
    display_name = ""
    # Check for encoded display name: "lat,lon|Display Name"
    if "|" in location:
        parts = location.split("|", 1)
        location = parts[0]
        display_name = parts[1].strip()

    # Check for "lat,lon" format (e.g., "18.5204,73.8567")
    if "," in location:
        parts = location.split(",")
        if len(parts) == 2:
            try:
                lat = float(parts[0].strip())
                lon = float(parts[1].strip())
                if -90 <= lat <= 90 and -180 <= lon <= 180:
                    return {"lat": lat, "lon": lon}, display_name
            except ValueError:
                pass  # Not valid coordinates, treat as city name

    # Default: treat as city name
    return {"q": location}, display_name


# ---------------------------------------------------------------------------
# OpenWeatherMap API integration
# ---------------------------------------------------------------------------
async def fetch_weather(location: str) -> WeatherResponse:
    """
    Fetch current weather and 5-day forecast from OpenWeatherMap.
    Accepts either a city name ("New Delhi") or coordinates ("28.6139,77.2090").
    Falls back to mock data if API key is missing or call fails.
    """
    api_key = settings.WEATHER_API_KEY

    # Use mock data if no real API key
    if not api_key or api_key == "demo_key_replace_me":
        print("[WARN] Weather API key not configured - using mock data")
        return _get_mock_weather(location)

    try:
        # Detect if location is lat,lon coordinates
        location_params, display_name = _parse_location(location)

        async with httpx.AsyncClient(timeout=5.0) as client:
            # --- Current weather ---
            current_resp = await client.get(
                f"{settings.WEATHER_API_BASE_URL}/weather",
                params={
                    **location_params,
                    "appid": api_key,
                    "units": "metric",
                },
            )

            if current_resp.status_code != 200:
                print(f"[WARN] Weather API error ({current_resp.status_code}) - using fallback")
                return _get_mock_weather(location)

            current_data = current_resp.json()

            # --- 5-day forecast ---
            forecast_resp = await client.get(
                f"{settings.WEATHER_API_BASE_URL}/forecast",
                params={
                    **location_params,
                    "appid": api_key,
                    "units": "metric",
                },
            )

            forecast_entries = []
            if forecast_resp.status_code == 200:
                forecast_data = forecast_resp.json()
                forecast_entries = _parse_forecast(forecast_data)

            # --- Parse current weather ---
            if display_name:
                resolved_location = display_name
            else:
                resolved_location = f"{current_data.get('name', location)}, {current_data.get('sys', {}).get('country', '')}"

            current_weather = CurrentWeather(
                temperature=round(current_data["main"]["temp"], 1),
                humidity=current_data["main"]["humidity"],
                precipitation=current_data.get("rain", {}).get("1h", 0.0),
                wind_speed=round(current_data["wind"]["speed"] * 3.6, 1),  # m/s → km/h
                cloud_cover=current_data["clouds"]["all"],
                description=current_data["weather"][0]["description"].title(),
                icon=current_data["weather"][0]["icon"],
            )

            return WeatherResponse(
                location=resolved_location.strip(", "),
                current=current_weather,
                forecast=forecast_entries[:5],  # 5-day forecast
                is_fallback=False,
            )

    except Exception as e:
        print(f"[WARN] Weather fetch failed: {e} - using fallback")
        if settings.WEATHER_FALLBACK_ENABLED:
            return _get_mock_weather(location)
        return _get_mock_weather(location)


def _parse_forecast(data: dict) -> list[ForecastDay]:
    """Parse OpenWeatherMap 5-day/3-hour forecast into daily summaries."""
    daily: dict[str, list] = {}

    for entry in data.get("list", []):
        date_str = entry["dt_txt"][:10]  # "2026-04-16"
        if date_str not in daily:
            daily[date_str] = []
        daily[date_str].append(entry)

    forecast_days = []
    for date_str, entries in list(daily.items())[:5]:
        temps = [e["main"]["temp"] for e in entries]
        humidities = [e["main"]["humidity"] for e in entries]
        winds = [e["wind"]["speed"] for e in entries]
        rain_count = sum(1 for e in entries if e.get("rain", {}).get("3h", 0) > 0)
        description = entries[len(entries) // 2]["weather"][0]["description"].title()

        forecast_days.append(
            ForecastDay(
                date=date_str,
                temp_high=round(max(temps), 0),
                temp_low=round(min(temps), 0),
                humidity=int(sum(humidities) / len(humidities)),
                rain_probability=min(100, int(rain_count / len(entries) * 100) + 10),
                wind_speed=round(sum(winds) / len(winds) * 3.6, 1),
                description=description,
            )
        )

    return forecast_days
