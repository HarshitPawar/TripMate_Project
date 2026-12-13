
from datetime import date, timedelta

import pytest

from app.tools.weather_service import (
    parse_requested_period,
    describe_weather_code,
    get_city_coordinates,
    get_weather_data,
)


def test_parse_today():
    start, end = parse_requested_period("today")

    assert start == date.today()
    assert end == date.today()


def test_parse_tomorrow():
    start, end = parse_requested_period("tomorrow")

    expected = date.today() + timedelta(days=1)

    assert start == expected
    assert end == expected


def test_parse_specific_date():
    start, end = parse_requested_period("2026-12-20")

    assert start == date(2026, 12, 20)
    assert end == date(2026, 12, 20)


def test_parse_month():
    start, end = parse_requested_period("2026-12")

    assert start == date(2026, 12, 1)
    assert end == date(2026, 12, 31)


def test_invalid_period():
    with pytest.raises(ValueError):
        parse_requested_period("next summer")


def test_empty_period():
    with pytest.raises(ValueError):
        parse_requested_period("")


def test_weather_code():
    assert describe_weather_code(0) == "Clear sky"
    assert describe_weather_code(61) == "Slight rain"


def test_empty_city():
    with pytest.raises(ValueError):
        get_city_coordinates("")


def test_geocoding_api(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "results": [
                    {
                        "name": "Tokyo",
                        "country": "Japan",
                        "latitude": 35.6762,
                        "longitude": 139.6503,
                        "timezone": "Asia/Tokyo",
                    }
                ]
            }

    def fake_get(*args, **kwargs):
        return FakeResponse()

    monkeypatch.setattr(
        "app.tools.weather_service.requests.get",
        fake_get,
    )

    result = get_city_coordinates("Tokyo")

    assert result["name"] == "Tokyo"
    assert result["country"] == "Japan"
    assert result["latitude"] == 35.6762


def test_forecast_api(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "daily": {
                    "time": ["2026-12-12"],
                    "weather_code": [0],
                    "temperature_2m_max": [25.0],
                    "temperature_2m_min": [15.0],
                    "precipitation_probability_max": [10],
                    "precipitation_sum": [0.0],
                    "wind_speed_10m_max": [12.0],
                }
            }

    def fake_get(*args, **kwargs):
        return FakeResponse()

    monkeypatch.setattr(
        "app.tools.weather_service.requests.get",
        fake_get,
    )

    result = get_weather_data(35.6762, 139.6503)

    assert result["daily"]["temperature_2m_max"] == [25.0]

