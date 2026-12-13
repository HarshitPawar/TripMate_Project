
import pytest

from app.tools import weather_tool


def test_weather_tool_success(monkeypatch):
    expected = {
        "city": "Tokyo",
        "country": "Japan",
        "requested_period": "today",
        "forecast": [],
        "forecast_days_returned": 0,
        "source": "Open-Meteo",
        "attribution": "Weather data by Open-Meteo.com",
        "forecast_limit": "Forecasts are available for up to 16 days.",
    }

    def fake_forecast(city, date_or_month):
        return expected

    monkeypatch.setattr(
        weather_tool,
        "build_weather_forecast",
        fake_forecast,
    )

    result = weather_tool.get_weather_forecast("Tokyo", "today")

    assert result["city"] == "Tokyo"
    assert result["source"] == "Open-Meteo"


def test_weather_tool_empty_city():
    with pytest.raises(ValueError):
        weather_tool.get_weather_forecast("", "today")


def test_weather_tool_empty_date():
    with pytest.raises(ValueError):
        weather_tool.get_weather_forecast("Tokyo", "")
