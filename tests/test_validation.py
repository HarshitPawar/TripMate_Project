
import pytest
from pydantic import ValidationError

from app.agent.validation import (
    UserQuery,
    DestinationQuery,
    WeatherQuery,
)


def test_valid_user_query():
    result = UserQuery(query="What can I visit in Tokyo?")

    assert result.query == "What can I visit in Tokyo?"


def test_user_query_is_trimmed():
    result = UserQuery(query="  Hello TripMate  ")

    assert result.query == "Hello TripMate"


def test_empty_user_query():
    with pytest.raises(ValidationError):
        UserQuery(query="")


def test_whitespace_user_query():
    with pytest.raises(ValidationError):
        UserQuery(query="   ")


def test_user_query_too_long():
    with pytest.raises(ValidationError):
        UserQuery(query="a" * 2001)


def test_valid_destination_query():
    result = DestinationQuery(
        query="Popular attractions in Paris"
    )

    assert result.query == "Popular attractions in Paris"


def test_empty_destination_query():
    with pytest.raises(ValidationError):
        DestinationQuery(query=" ")


def test_valid_weather_query():
    result = WeatherQuery(
        city="Tokyo",
        date_or_month="tomorrow",
    )

    assert result.city == "Tokyo"
    assert result.date_or_month == "tomorrow"


def test_empty_weather_city():
    with pytest.raises(ValidationError):
        WeatherQuery(
            city=" ",
            date_or_month="tomorrow",
        )


def test_empty_weather_period():
    with pytest.raises(ValidationError):
        WeatherQuery(
            city="Tokyo",
            date_or_month=" ",
        )
