"""Forecasted weather data fetcher."""

from typing import Dict, Any, Optional, List
from .base import BaseWeatherFetcher
from ..utils.config import Config
from ..utils.storage import DataStorage
from ..utils.datetime_utils import get_current_datetime_string


class ForecastWeatherFetcher(BaseWeatherFetcher):
    """Fetcher for forecasted weather data from OpenWeatherMap API."""

    def __init__(
        self,
        config: Optional[Config] = None,
        api_key: Optional[str] = None,
        exclude: Optional[List[str]] = None,
    ):
        """Initialize forecast weather fetcher.

        Args:
            config: Configuration object.
            api_key: API key.
            exclude: List of data blocks to exclude.
                Options: 'current', 'minutely', 'hourly', 'daily', 'alerts'
        """
        super().__init__(config, api_key)
        self.exclude = exclude or []
        self.storage = DataStorage()

        self._build_api_url()
        self._build_exclusion_params()

    def _build_api_url(self):
        """Build the API URL for forecast endpoint."""
        base_url = self.config.get("api", "base_url")
        endpoint = self.config.get("api", "forecast_url", default="/onecall")
        self._api_url = f"{base_url}{endpoint}"
        self.logger.debug(f"API URL: {self._api_url}")

    def _build_exclusion_params(self):
        """Build exclusion parameters for forecast request."""
        if not self.exclude:
            default_exclude = self.config.get(
                "default_settings", "exclude", default="minutely"
            )
            self.exclude = [default_exclude]

        exclude_str = ",".join(self.exclude)
        self._params["exclude"] = exclude_str
        self.logger.debug(f"Excluding: {exclude_str}")

    def get_api_data(self) -> Dict[str, Any]:
        """Fetch forecast weather data from API.

        Returns:
            Dictionary containing forecast weather data.

        Raises:
            APIRequestError: If API request fails.
        """
        try:
            data = self._make_request(self._api_url, self._params)
            self.logger.info("Forecast weather data fetched successfully")
            return data
        except Exception as e:
            self.logger.error(f"Failed to fetch forecast weather data: {e}")
            raise

    def get_data_save_path(self) -> str:
        """Get file path for saving forecast weather data.

        Returns:
            File path string.
        """
        filename = f"ForecastWeather_{get_current_datetime_string()}.json"
        return f"{self.storage.output_directory}/Forecast/{filename}"

    def save_data(self, data: Dict[str, Any]) -> str:
        """Save forecast weather data to file.

        Args:
            data: Weather data to save.

        Returns:
            Path to saved file.
        """
        return self.storage.save_json(
            data, filename="forecast.json", subdirectory="Forecast"
        )

    def get_hourly_data(self) -> list:
        """Extract hourly data from forecast response.

        Returns:
            List of hourly weather data entries.
        """
        data = self.get_api_data()
        return data.get("hourly", [])

    def get_daily_data(self) -> list:
        """Extract daily data from forecast response.

        Returns:
            List of daily weather data entries.
        """
        data = self.get_api_data()
        return data.get("daily", [])

    def get_current_data(self) -> Dict[str, Any]:
        """Extract current weather from forecast response.

        Returns:
            Dictionary with current weather data.
        """
        data = self.get_api_data()
        return data.get("current", {})

    def get_alerts(self) -> List[Dict[str, Any]]:
        """Extract weather alerts from forecast response.

        Returns:
            List of weather alert dictionaries.
        """
        data = self.get_api_data()
        return data.get("alerts", [])

    def get_formatted_summary(self) -> str:
        """Get formatted summary of forecast weather.

        Returns:
            Formatted weather summary string.
        """
        try:
            data = self.get_api_data()

            current = data.get("current", {})
            temp = current.get("temp", 0)
            weather = current.get("weather", [{}])[0].get("main", "Unknown")
            humidity = current.get("humidity", 0)

            hourly_count = len(data.get("hourly", []))
            daily_count = len(data.get("daily", []))
            alerts_count = len(data.get("alerts", []))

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
                f"Current weather ({date_str}):\n"
                f"  Temperature: {temp:.1f}{temp_symbol}\n"
                f"  Conditions: {weather}\n"
                f"  Humidity: {humidity}%\n\n"
                f"Forecast includes:\n"
                f"  {hourly_count} hourly forecasts\n"
                f"  {daily_count} daily forecasts\n"
                f"  {alerts_count} active alerts"
            )

            return summary

        except Exception as e:
            self.logger.error(f"Failed to format summary: {e}")
            return f"Error: {e}"


if __name__ == "__main__":
    print("ForecastWeatherFetcher module loaded successfully.")
