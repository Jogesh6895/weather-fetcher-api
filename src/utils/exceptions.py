"""Custom exceptions for the weather application."""


class WeatherAppError(Exception):
    """Base exception for all weather application errors."""

    pass


class ConfigurationError(WeatherAppError):
    """Exception raised for configuration-related errors."""

    pass


class APIKeyError(WeatherAppError):
    """Exception raised when API key is missing or invalid."""

    pass


class APIRequestError(WeatherAppError):
    """Exception raised when API request fails."""

    pass


class RateLimitError(APIRequestError):
    """Exception raised when API rate limit is exceeded."""

    pass


class InvalidLocationError(WeatherAppError):
    """Exception raised for invalid location parameters."""

    pass


class DataValidationError(WeatherAppError):
    """Exception raised when data validation fails."""

    pass


class StorageError(WeatherAppError):
    """Exception raised for file storage errors."""

    pass


class VisualizationError(WeatherAppError):
    """Exception raised when visualization generation fails."""

    pass


class EncryptionError(WeatherAppError):
    """Exception raised for encryption/decryption errors."""

    pass
