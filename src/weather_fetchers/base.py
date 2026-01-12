"""Abstract base class for weather data fetchers."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import requests
from ..utils.config import Config
from ..utils.logger import get_logger
from ..utils.exceptions import APIRequestError, RateLimitError, APIKeyError


class BaseWeatherFetcher(ABC):
    """Abstract base class for all weather data fetchers.

    All weather fetchers must inherit from this class and implement
    the abstract methods.
    """

    def __init__(
        self,
        config: Optional[Config] = None,
        api_key: Optional[str] = None,
    ):
        """Initialize base weather fetcher.

        Args:
            config: Configuration object. If None, uses global config.
            api_key: API key. If None, loads from config or encrypted storage.
        """
        self.config = config
        self.logger = get_logger(self.__class__.__name__)
        self._api_key: Optional[str] = None
        self._api_url: str = ""
        self._location: Dict[str, Any] = {}
        self._params: Dict[str, Any] = {}

        self._initialize(api_key)

    def _initialize(self, api_key: Optional[str]):
        """Initialize fetcher with configuration and API key.

        Args:
            api_key: Optional API key.
        """
        from ..utils.config import get_config

        if self.config is None:
            self.config = get_config()

        self._load_api_key(api_key)
        self._load_location()
        self._build_params()

    def _load_api_key(self, api_key: Optional[str]):
        """Load API key from parameter, config, or encrypted storage.

        Args:
            api_key: Optional API key from parameter.

        Raises:
            APIKeyError: If API key cannot be loaded.
        """
        if api_key:
            self._api_key = api_key
        else:
            self._api_key = self.config.get_api_key()

        if not self._api_key:
            try:
                from ..utils.security import get_api_key

                self._api_key = get_api_key()
            except Exception as e:
                self.logger.warning(
                    f"Failed to load API key from encrypted storage: {e}"
                )

        if not self._api_key:
            raise APIKeyError(
                "API key not found. Please set OPENWEATHER_API_KEY environment variable "
                "or use setup_api_key() function to configure."
            )

        self.logger.debug("API key loaded successfully")

    def _load_location(self):
        """Load location configuration from config."""
        self._location = self.config.get_location()
        self.logger.debug(
            f"Location loaded: {self._location['latitude']}, "
            f"{self._location['longitude']}"
        )

    def _build_params(self):
        """Build base parameters for API requests."""
        units = self.config.get("default_settings", "units", default="metric")
        language_code = self.config.get("languages", "english", default="en")

        self._params = {
            "lat": self._location["latitude"],
            "lon": self._location["longitude"],
            "appid": self._api_key,
            "units": units,
            "lang": language_code,
        }

    def _make_request(
        self, url: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Make HTTP request to API.

        Args:
            url: API endpoint URL.
            params: Query parameters for request.

        Returns:
            JSON response data.

        Raises:
            APIRequestError: If request fails.
            RateLimitError: If rate limit is exceeded.
        """
        if params is None:
            params = self._params

        try:
            self.logger.info(f"Making request to {url}")
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            return response.json()

        except requests.exceptions.HTTPError as e:
            status_code = response.status_code

            if status_code == 401:
                raise APIKeyError("Invalid API key")
            elif status_code == 404:
                raise APIRequestError("Invalid location or data not found")
            elif status_code == 429:
                raise RateLimitError("API rate limit exceeded")
            else:
                raise APIRequestError(f"HTTP error {status_code}: {e}")

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed: {e}")
            raise APIRequestError(f"Request failed: {e}")

    @abstractmethod
    def get_api_data(self) -> Dict[str, Any]:
        """Fetch data from weather API.

        Returns:
            Dictionary containing weather data.

        Raises:
            APIRequestError: If API request fails.
        """
        pass

    @abstractmethod
    def get_data_save_path(self) -> str:
        """Get the file path for saving fetched data.

        Returns:
            File path string.
        """
        pass

    def get_api_key(self) -> str:
        """Get the API key being used.

        Returns:
            API key string.
        """
        return self._api_key

    def get_params(self) -> Dict[str, Any]:
        """Get current API parameters.

        Returns:
            Parameters dictionary.
        """
        return self._params.copy()


if __name__ == "__main__":
    print("BaseWeatherFetcher is an abstract class.")
    print("Inherit from this class to create custom weather fetchers.")
