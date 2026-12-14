
from app.agent import tool_registry
from pydantic import ValidationError
import pytest

def test_destination_tool_success(monkeypatch):
    def fake_search(query):
        return ["Tokyo has several popular attractions."]

    monkeypatch.setattr(
        tool_registry,
        "search_destination_guide",
        fake_search,
    )

    result = tool_registry.destination_guide_tool.invoke({
        "query": "Tokyo attractions"
    })

    assert result["ok"] is True
    assert result["tool"] == "destination_guide_tool"
    assert len(result["results"]) == 1


def test_destination_tool_failure(monkeypatch):
    def fake_search(query):
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(
        tool_registry,
        "search_destination_guide",
        fake_search,
    )

    result = tool_registry.destination_guide_tool.invoke({
        "query": "Tokyo attractions"
    })

    assert result["ok"] is False
    assert "temporarily unavailable" in result["error"]


def test_weather_tool_success(monkeypatch):
    def fake_weather(city, date_or_month):
        return {
            "city": city,
            "requested_period": date_or_month,
            "forecast": [],
        }

    monkeypatch.setattr(
        tool_registry,
        "get_weather_forecast",
        fake_weather,
    )

    result = tool_registry.weather_forecast_tool.invoke({
        "city": "Tokyo",
        "date_or_month": "tomorrow",
    })

    assert result["ok"] is True
    assert result["data"]["city"] == "Tokyo"


def test_weather_tool_failure(monkeypatch):
    def fake_weather(city, date_or_month):
        raise RuntimeError("Weather API unavailable")

    monkeypatch.setattr(
        tool_registry,
        "get_weather_forecast",
        fake_weather,
    )

    result = tool_registry.weather_forecast_tool.invoke({
        "city": "Tokyo",
        "date_or_month": "tomorrow",
    })

    assert result["ok"] is False
    assert "temporarily unavailable" in result["error"]


def test_weather_tool_validation():
    with pytest.raises(ValidationError):
        tool_registry.weather_forecast_tool.invoke({
            "city": "T",
            "date_or_month": "tomorrow",
        })
