
from pydantic import BaseModel, Field, field_validator


class UserQuery(BaseModel):
    """Validate an incoming TripMate user query."""

    query: str = Field(
        min_length=1,
        max_length=2000,
        description="Natural-language travel question",
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Query cannot contain only whitespace.")

        return value


class DestinationQuery(BaseModel):
    """Validate a destination guide search."""

    query: str = Field(min_length=2, max_length=500)

    @field_validator("query")
    @classmethod
    def validate_destination_query(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Destination query cannot be empty.")

        return value


class WeatherQuery(BaseModel):
    """Validate a weather request."""

    city: str = Field(min_length=2, max_length=100)

    date_or_month: str = Field(
        min_length=1,
        max_length=10,
    )

    @field_validator("city")
    @classmethod
    def validate_city(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("City cannot be empty.")

        return value

    @field_validator("date_or_month")
    @classmethod
    def validate_period(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Date or month cannot be empty.")

        return value
