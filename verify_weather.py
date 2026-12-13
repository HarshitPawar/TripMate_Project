
from app.tools.weather_tool import get_weather_forecast


def main():
    print("\n========== TRIPMATE WEATHER TOOL ==========\n")

    city = input("Enter destination city: ").strip()

    # Use today's date for the first live API test.
    period = "today"

    try:
        result = get_weather_forecast(city, period)

        print(f"\nCity: {result['city']}")
        print(f"Country: {result['country']}")
        print(f"Requested period: {result['requested_period']}")

        print("\n---------- WEATHER FORECAST ----------")

        for item in result["forecast"]:
            print(f"\nDate: {item['date']}")
            print(f"Condition: {item['condition']}")
            print(
                f"Temperature: {item['temperature_min_c']}°C "
                f"to {item['temperature_max_c']}°C"
            )
            print(
                "Rain probability: "
                f"{item['precipitation_probability_percent']}%"
            )
            print(f"Rainfall: {item['precipitation_mm']} mm")
            print(f"Wind speed: {item['max_wind_speed_kmh']} km/h")

        print(f"\nSource: {result['attribution']}")
        print("\n========== COMPLETED ==========")

    except (ValueError, RuntimeError) as error:
        print(f"\nWeather request failed: {error}")


if __name__ == "__main__":
    main()
