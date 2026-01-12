"""Current weather data fetcher."""

from typing import Dict, Any, Optional
from .base import BaseWeatherFetcher
from ..utils.config import Config
from ..utils.storage import DataStorage
from ..utils.datetime_utils import get_current_datetime_string


class CurrentWeatherFetcher(BaseWeatherFetcher):
    """Fetcher for current weather data from OpenWeatherMap API."""

    def __init__(
        self,
        config: Optional[Config] = None,
        api_key: Optional[str] = None,
        location_name: Optional[str] = None,
    ):
        """Initialize current weather fetcher.

        Args:
            config: Configuration object.
            api_key: API key.
            location_name: City name to fetch weather for.
                If provided, uses city name instead of lat/lon.
        """
        super().__init__(config, api_key)
        self.location_name = location_name
        self.storage = DataStorage()

        if self.location_name:
            self._params = {
                "q": self.location_name,
                "appid": self._api_key,
                "units": self._params.get("units", "metric"),
                "lang": self._params.get("lang", "en"),
            }

        self._build_api_url()

    def _build_api_url(self):
        """Build the API URL for current weather endpoint."""
        base_url = self.config.get("api", "base_url")
        endpoint = self.config.get("api", "current_weather_url", default="/weather")
        self._api_url = f"{base_url}{endpoint}"
        self.logger.debug(f"API URL: {self._api_url}")

    def get_api_data(self) -> Dict[str, Any]:
        """Fetch current weather data from API.

        Returns:
            Dictionary containing current weather data.

        Raises:
            APIRequestError: If API request fails.
        """
        try:
            data = self._make_request(self._api_url, self._params)
            self.logger.info("Current weather data fetched successfully")
            return data
        except Exception as e:
            self.logger.error(f"Failed to fetch current weather data: {e}")
            raise

    def get_data_save_path(self) -> str:
        """Get file path for saving current weather data.

        Returns:
            File path string.
        """
        filename = f"CurrentWeather_{get_current_datetime_string()}.json"
        return f"{self.storage.output_directory}/Current/{filename}"

    def save_data(self, data: Dict[str, Any]) -> str:
        """Save current weather data to file.

        Args:
            data: Weather data to save.

        Returns:
            Path to saved file.
        """
        return self.storage.save_json(
            data, filename="current_weather.json", subdirectory="Current"
        )

    def get_temperature(self) -> Optional[float]:
        """Extract temperature from weather data.

        Returns:
            Temperature value or None if not available.
        """
        data = self.get_api_data()
        main_data = data.get("main", {})
        temp = main_data.get("temp")

        if temp is not None:
            units = self._params.get("units", "metric")
            if units == "imperial":
                self.logger.info(f"Temperature: {temp:.1f}°F")
            elif units == "standard":
                self.logger.info(f"Temperature: {temp:.1f}K")
            else:
                self.logger.info(f"Temperature: {temp:.1f}°C")

        return temp

    def get_formatted_summary(self) -> str:
        """Get formatted summary of current weather.

        Returns:
            Formatted weather summary string.
        """
        try:
            data = self.get_api_data()

            location = data.get("name", "Unknown")
            temp = data.get("main", {}).get("temp", 0)
            weather = data.get("weather", [{}])[0].get("main", "Unknown")
            humidity = data.get("main", {}).get("humidity", 0)
            wind_speed = data.get("wind", {}).get("speed", 0)

            units = self._params.get("units", "metric")
            temp_symbol = (
                "°C" if units == "metric" else "°F" if units == "imperial" else "K"
            )

            summary = (
                f"Current weather in {location}:\n"
                f"  Temperature: {temp:.1f}{temp_symbol}\n"
                f"  Conditions: {weather}\n"
                f"  Humidity: {humidity}%\n"
                f"  Wind Speed: {wind_speed} m/s"
            )

            return summary

        except Exception as e:
            self.logger.error(f"Failed to format summary: {e}")
            return f"Error: {e}"


if __name__ == "__main__":
    print("CurrentWeatherFetcher module loaded successfully.")
