"""Historical weather data fetcher."""

from typing import Dict, Any, Optional
from .base import BaseWeatherFetcher
from ..utils.config import Config
from ..utils.storage import DataStorage
from ..utils.datetime_utils import (
    get_current_datetime_string,
    get_days_before_timestamp,
)


class HistoricalWeatherFetcher(BaseWeatherFetcher):
    """Fetcher for historical weather data from OpenWeatherMap API.

    Note: Historical data requires a paid subscription to OpenWeatherMap.
    Free tier supports up to 5 days of historical data.
    """

    def __init__(
        self,
        config: Optional[Config] = None,
        api_key: Optional[str] = None,
        days_back: int = 1,
    ):
        """Initialize historical weather fetcher.

        Args:
            config: Configuration object.
            api_key: API key.
            days_back: Number of days back to fetch data (1-5 for free tier).
        """
        super().__init__(config, api_key)
        self.days_back = days_back
        self.storage = DataStorage()

        if self.days_back < 1:
            self.days_back = 1
        elif self.days_back > 5:
            self.logger.warning(
                "Free tier supports only up to 5 days back. Setting to 5."
            )
            self.days_back = 5

        self._build_api_url()
        self._build_timestamp()

    def _build_api_url(self):
        """Build the API URL for historical weather endpoint."""
        base_url = self.config.get("api", "base_url")
        endpoint = self.config.get(
            "api", "historical_url", default="/onecall/timemachine"
        )
        self._api_url = f"{base_url}{endpoint}"
        self.logger.debug(f"API URL: {self._api_url}")

    def _build_timestamp(self):
        """Build timestamp for historical data request."""
        tz = self._location.get("timezone", "UTC")
        self._params["dt"] = get_days_before_timestamp(days=self.days_back, tz_str=tz)
        self.logger.debug(
            f"Fetching data for {self.days_back} day(s) back "
            f"(timestamp: {self._params['dt']})"
        )

    def get_api_data(self) -> Dict[str, Any]:
        """Fetch historical weather data from API.

        Returns:
            Dictionary containing historical weather data.

        Raises:
            APIRequestError: If API request fails.
        """
        try:
            data = self._make_request(self._api_url, self._params)
            self.logger.info(
                f"Historical weather data fetched successfully for "
                f"{self.days_back} day(s) back"
            )
            return data
        except Exception as e:
            self.logger.error(f"Failed to fetch historical weather data: {e}")
            raise

    def get_data_save_path(self) -> str:
        """Get file path for saving historical weather data.

        Returns:
            File path string.
        """
        filename = (
            f"HistoricalWeather_{self.days_back}days_"
            f"{get_current_datetime_string()}.json"
        )
        return f"{self.storage.output_directory}/Historical/{filename}"

    def save_data(self, data: Dict[str, Any]) -> str:
        """Save historical weather data to file.

        Args:
            data: Weather data to save.

        Returns:
            Path to saved file.
        """
        filename = f"historical_{self.days_back}days.json"
        return self.storage.save_json(
            data, filename=filename, subdirectory="Historical"
        )

    def get_hourly_data(self) -> list:
        """Extract hourly data from historical weather response.

        Returns:
            List of hourly weather data entries.
        """
        data = self.get_api_data()
        return data.get("hourly", [])

    def get_formatted_summary(self) -> str:
        """Get formatted summary of historical weather.

        Returns:
            Formatted weather summary string.
        """
        try:
            data = self.get_api_data()

            current = data.get("current", {})
            temp = current.get("temp", 0)
            weather = (
                data.get("current", {}).get("weather", [{}])[0].get("main", "Unknown")
            )
            humidity = current.get("humidity", 0)

            from ..utils.datetime_utils import (
                get_datetime_obj_from_timestamp,
                get_datetime_string_from_datetime_object,
            )

            dt = get_datetime_obj_from_timestamp(current.get("dt", 0))
            date_str = get_datetime_string_from_datetime_object(dt, option="dt")

            units = self._params.get("units", "metric")
            temp_symbol = (
                "°C" if units == "metric" else "°F" if units == "imperial" else "K"
            )

            summary = (
                f"Historical weather for {date_str} "
                f"({self.days_back} day(s) ago):\n"
                f"  Temperature: {temp:.1f}{temp_symbol}\n"
                f"  Conditions: {weather}\n"
                f"  Humidity: {humidity}%\n"
                f"  Hourly data points: {len(data.get('hourly', []))}"
            )

            return summary

        except Exception as e:
            self.logger.error(f"Failed to format summary: {e}")
            return f"Error: {e}"


if __name__ == "__main__":
    print("HistoricalWeatherFetcher module loaded successfully.")
