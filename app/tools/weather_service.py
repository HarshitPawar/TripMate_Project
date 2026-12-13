
import logging
from datetime import date, timedelta
from calendar import monthrange

import requests

logger = logging.getLogger(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

REQUEST_TIMEOUT = 15
MAX_FORECAST_DAYS = 16


def get_city_coordinates(city: str) -> dict:
    """Find a city's latitude, longitude and country."""

    if not city or not city.strip():
        raise ValueError("City name cannot be empty.")

    params = {
        "name": city.strip(),
        "count": 5,
        "language": "en",
        "format": "json",
    }

    try:
        response = requests.get(
            GEOCODING_URL,
            params=params,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()

        locations = data.get("results", [])

        if not locations:
            raise ValueError(f"City '{city}' was not found.")

        # Prefer an exact city-name match when available.
        location = next(
            (
                item for item in locations
                if item["name"].lower() == city.strip().lower()
            ),
            locations[0],
        )

        return {
            "name": location["name"],
            "country": location.get("country", "Unknown"),
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "timezone": location.get("timezone", "auto"),
        }

    except requests.RequestException as error:
        logger.exception("Open-Meteo geocoding request failed.")
        raise RuntimeError("Unable to find the requested city.") from error


def parse_requested_period(date_or_month: str) -> tuple[date, date]:
    """
    Accept:
      today
      tomorrow
      YYYY-MM-DD
      YYYY-MM

    For a month request, return that month's date range.
    The caller will limit results to the available forecast window.
    """

    if not date_or_month or not date_or_month.strip():
        raise ValueError("Please provide a date or month.")

    value = date_or_month.strip().lower()
    today = date.today()

    if value == "today":
        return today, today

    if value == "tomorrow":
        tomorrow = today + timedelta(days=1)
        return tomorrow, tomorrow

    try:
        if len(value) == 10:
            selected_date = date.fromisoformat(value)
            return selected_date, selected_date

        if len(value) == 7:
            selected_month = date.fromisoformat(value + "-01")
            last_day = monthrange(
                selected_month.year,
                selected_month.month,
            )[1]

            return (
                selected_month,
                date(
                    selected_month.year,
                    selected_month.month,
                    last_day,
                ),
            )

    except ValueError as error:
        raise ValueError(
            "Use today, tomorrow, YYYY-MM-DD or YYYY-MM."
        ) from error

    raise ValueError(
        "Unsupported period. Use today, tomorrow, YYYY-MM-DD or YYYY-MM."
    )


def get_weather_data(
    latitude: float,
    longitude: float,
    timezone: str = "auto",
) -> dict:
    """Fetch up to 16 days of daily weather data."""

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max,"
            "precipitation_sum,"
            "wind_speed_10m_max"
        ),
        "forecast_days": MAX_FORECAST_DAYS,
        "timezone": timezone,
    }

    try:
        response = requests.get(
            FORECAST_URL,
            params=params,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        logger.exception("Open-Meteo forecast request failed.")
        raise RuntimeError("Unable to retrieve weather forecast.") from error


def describe_weather_code(code: int) -> str:
    """Convert WMO weather codes into readable descriptions."""

    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snowfall",
        73: "Moderate snowfall",
        75: "Heavy snowfall",
        80: "Rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with hail",
        99: "Thunderstorm with heavy hail",
    }

    return descriptions.get(code, "Unknown weather condition")


def build_weather_forecast(
    city: str,
    date_or_month: str,
) -> dict:
    """Combine geocoding and forecast data into one result."""

    start_date, end_date = parse_requested_period(date_or_month)

    today = date.today()
    latest_available_date = today + timedelta(
        days=MAX_FORECAST_DAYS - 1
    )

    # Reject requests outside the available forecast horizon.
    if end_date < today or start_date > latest_available_date:
        raise ValueError(
            f"Forecasts are available from {today} "
            f"through {latest_available_date} only."
        )

    location = get_city_coordinates(city)

    weather_data = get_weather_data(
        latitude=location["latitude"],
        longitude=location["longitude"],
        timezone=location["timezone"],
    )

    daily = weather_data.get("daily", {})
    dates = daily.get("time", [])

    forecast = []

    for index, forecast_date in enumerate(dates):
        forecast_day = date.fromisoformat(forecast_date)

        if not start_date <= forecast_day <= end_date:
            continue

        code = daily["weather_code"][index]

        forecast.append({
            "date": forecast_date,
            "condition": describe_weather_code(code),
            "temperature_max_c": daily["temperature_2m_max"][index],
            "temperature_min_c": daily["temperature_2m_min"][index],
            "precipitation_probability_percent": (
                daily["precipitation_probability_max"][index]
            ),
            "precipitation_mm": daily["precipitation_sum"][index],
            "max_wind_speed_kmh": daily["wind_speed_10m_max"][index],
        })

    if not forecast:
        raise ValueError(
            "No forecast data is available for the requested period."
        )

    return {
        "city": location["name"],
        "country": location["country"],
        "requested_period": date_or_month,
        "forecast": forecast,
        "forecast_days_returned": len(forecast),
        "source": "Open-Meteo",
        "attribution": "Weather data by Open-Meteo.com",
        "forecast_limit": "Forecasts are available for up to 16 days.",
    }
