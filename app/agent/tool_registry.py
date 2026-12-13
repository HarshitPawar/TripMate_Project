
import logging

from pydantic import BaseModel, Field
from langchain_core.tools import tool
from pydantic import BaseModel, Field, field_validator

from app.tools.destination_tool import search_destination_guide
from app.tools.weather_tool import get_weather_forecast

logger = logging.getLogger(__name__)


class DestinationToolInput(BaseModel):
    query: str = Field(min_length=2, max_length=500)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Destination query cannot be empty.")
        return value


class WeatherToolInput(BaseModel):
    city: str = Field(min_length=2, max_length=100)
    date_or_month: str = Field(min_length=1, max_length=10)

    @field_validator("city", "date_or_month")
    @classmethod
    def strip_and_validate(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Tool arguments cannot be empty.")
        return value


@tool(args_schema=DestinationToolInput)
def destination_guide_tool(query: str) -> dict:
    """
    Search TripMate destination guides for attractions, customs,
    transport, food, safety and other destination information.
    """

    try:
        results = search_destination_guide(query)

        return {
            "ok": True,
            "tool": "destination_guide_tool",
            "results": results,
        }

    except Exception:
        logger.exception(
            "Destination guide tool failed.",
            extra={
                "event": "tool_error",
                "tool": "destination_guide_tool",
                "status": "failed",
            },
        )

        return {
            "ok": False,
            "tool": "destination_guide_tool",
            "error": (
                "Destination guide search is temporarily unavailable. "
                "Do not invent destination information."
            ),
        }


@tool(args_schema=WeatherToolInput)
def weather_forecast_tool(city: str, date_or_month: str) -> dict:
    """
    Retrieve weather conditions for a destination city.

    Use for temperature, rain, wind and weather-related packing advice.
    Forecast availability is limited to the next 16 days.
    """

    try:
        result = get_weather_forecast(city, date_or_month)

        return {
            "ok": True,
            "tool": "weather_forecast_tool",
            "data": result,
        }

    except Exception as error:
        logger.exception(
            "Weather forecast tool failed.",
            extra={
                "event": "tool_error",
                "tool": "weather_forecast_tool",
                "status": "failed",
                "error_type": type(error).__name__,
            },
        )

        return {
            "ok": False,
            "tool": "weather_forecast_tool",
            "error": str(error) if isinstance(error, ValueError) else (
                "Weather service is temporarily unavailable. "
                "Do not invent weather information."
            ),
        }


TRIPMATE_TOOLS = [
    destination_guide_tool,
    weather_forecast_tool,
]
