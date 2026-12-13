
import logging

from app.tools.weather_service import build_weather_forecast

logger = logging.getLogger(__name__)


def get_weather_forecast(city: str, date_or_month: str) -> dict:
    """
    Get the weather forecast for a city on a requested date or month.

    Args:
        city: Destination city, for example Tokyo or Paris.
        date_or_month: today, tomorrow, YYYY-MM-DD or YYYY-MM.

    Returns:
        A dictionary containing location and daily weather information.
    """

    if not city or not city.strip():
        raise ValueError("Please provide a city name.")

    if not date_or_month or not date_or_month.strip():
        raise ValueError("Please provide a date or month.")

    try:
        logger.info(
            "Weather tool called. City=%s, Period=%s",
            city,
            date_or_month,
        )

        result = build_weather_forecast(
            city=city.strip(),
            date_or_month=date_or_month.strip(),
        )

        logger.info(
            "Weather forecast retrieved for %s.",
            result["city"],
        )

        return result

    except ValueError:
        raise

    except Exception as error:
        logger.exception("Weather tool execution failed.")
        raise RuntimeError(
            "TripMate could not retrieve the weather forecast."
        ) from error
