"""Configuration management module.

This module handles loading configuration from YAML files and
environment variables, with validation and defaults.
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
from dotenv import load_dotenv
from .exceptions import ConfigurationError


class Config:
    """Configuration manager for the weather application.

    Loads configuration from YAML files and environment variables,
    with fallback to defaults. Environment variables take precedence
    over YAML configuration.
    """

    DEFAULT_CONFIG = {
        "api": {
            "base_url": "https://api.openweathermap.org/data/2.5",
            "current_weather_url": "/weather",
            "forecast_url": "/onecall",
            "historical_url": "/onecall/timemachine",
        },
        "location": {
            "latitude": 20.2910,
            "longitude": 85.8456,
            "timezone": "Asia/Kolkata",
        },
        "units": {
            "standard": {"temperature": "K", "speed": "m/s"},
            "metric": {"temperature": "°C", "speed": "m/s"},
            "imperial": {"temperature": "°F", "speed": "mph"},
        },
        "languages": {"english": "en", "hindi": "hi"},
        "exclusion_options": ["current", "minutely", "hourly", "daily", "alerts"],
        "default_settings": {
            "units": "metric",
            "language": "english",
            "exclude": "minutely",
        },
        "output": {
            "directory": "outputs",
            "file_format": "json",
            "timestamp_format": "%d_%b_%Y_%H_%M_%S",
        },
        "visualization": {
            "enabled": True,
            "figure_size": [12, 6],
            "style": "darkgrid",
            "show_grid": True,
        },
        "logging": {
            "level": "INFO",
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "file": "weather_app.log",
            "max_bytes": 10485760,
            "backup_count": 5,
        },
        "api_rate_limit": {
            "calls_per_minute": 60,
            "calls_per_day": 1000,
        },
        "cache": {
            "enabled": False,
            "ttl_seconds": 3600,
            "directory": "cache",
        },
    }

    def __init__(
        self,
        config_path: Optional[str] = None,
        env_path: Optional[str] = None,
    ):
        """Initialize configuration.

        Args:
            config_path: Path to YAML configuration file.
                If None, looks for config/config.yaml.
            env_path: Path to .env file.
                If None, looks for .env in current directory.
        """
        self.config_path = (
            Path(config_path) if config_path else Path("config/config.yaml")
        )
        self.env_path = Path(env_path) if env_path else Path(".env")

        self._config: Dict[str, Any] = {}
        self._load_config()

    def _load_config(self):
        """Load configuration from multiple sources."""
        self._config = self.DEFAULT_CONFIG.copy()

        self._load_env_file()
        self._load_yaml_file()
        self._load_env_variables()
        self._validate_config()

    def _load_env_file(self):
        """Load environment variables from .env file."""
        if self.env_path.exists():
            load_dotenv(self.env_path)

    def _load_yaml_file(self):
        """Load configuration from YAML file."""
        if self.config_path.exists():
            try:
                with open(self.config_path, "r") as yaml_file:
                    yaml_config = yaml.safe_load(yaml_file)

                if yaml_config:
                    self._deep_merge(self._config, yaml_config)
            except Exception as e:
                raise ConfigurationError(f"Failed to load YAML config: {e}")

    def _load_env_variables(self):
        """Load configuration from environment variables.

        Environment variables take precedence over YAML configuration.
        """
        env_mapping = {
            "OPENWEATHER_API_KEY": ["api", "api_key"],
            "LATITUDE": ["location", "latitude"],
            "LONGITUDE": ["location", "longitude"],
            "TIMEZONE": ["location", "timezone"],
            "DEFAULT_UNITS": ["default_settings", "units"],
            "DEFAULT_LANGUAGE": ["default_settings", "language"],
            "DEFAULT_EXCLUDE": ["default_settings", "exclude"],
            "LOG_LEVEL": ["logging", "level"],
            "LOG_FILE": ["logging", "file"],
        }

        for env_var, path in env_mapping.items():
            value = os.getenv(env_var)
            if value is not None:
                self._set_nested_value(self._config, path, value)

    def _deep_merge(self, base: Dict, update: Dict):
        """Deep merge two dictionaries.

        Args:
            base: Base dictionary to merge into.
            update: Dictionary with updates to apply.
        """
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def _set_nested_value(self, config: Dict, path: list, value: Any):
        """Set a value in nested dictionary using path.

        Args:
            config: Configuration dictionary.
            path: List of keys to traverse.
            value: Value to set at path.
        """
        for key in path[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]

        config[path[-1]] = value

    def _validate_config(self):
        """Validate configuration values.

        Raises:
            ConfigurationError: If configuration is invalid.
        """
        try:
            float(self._config["location"]["latitude"])
            float(self._config["location"]["longitude"])
        except (ValueError, KeyError, TypeError):
            raise ConfigurationError("Invalid latitude or longitude in configuration")

        if self._config["default_settings"]["units"] not in [
            "standard",
            "metric",
            "imperial",
        ]:
            raise ConfigurationError("Invalid units in configuration")

    def get(self, *keys: str, default: Any = None) -> Any:
        """Get configuration value using dot notation.

        Args:
            *keys: Keys to traverse in configuration.
            default: Default value if key not found.

        Returns:
            Configuration value or default.

        Example:
            config.get('api', 'base_url')
            config.get('default_settings', 'units')
        """
        value = self._config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def set(self, *keys: str, value: Any):
        """Set configuration value using dot notation.

        Args:
            *keys: Keys to traverse in configuration.
            value: Value to set.

        Example:
            config.set('api', 'api_key', value='my_key')
            config.set('default_settings', 'units', value='imperial')
        """
        config = self._config
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]

        config[keys[-1]] = value

    def get_api_key(self) -> Optional[str]:
        """Get API key from configuration or environment.

        Returns:
            API key string or None if not set.
        """
        api_key = os.getenv("OPENWEATHER_API_KEY")
        if api_key:
            return api_key

        return self.get("api", "api_key")

    def get_location(self) -> Dict[str, Any]:
        """Get location configuration.

        Returns:
            Dictionary with latitude, longitude, and timezone.
        """
        return {
            "latitude": float(self.get("location", "latitude", default=0)),
            "longitude": float(self.get("location", "longitude", default=0)),
            "timezone": self.get("location", "timezone", default="UTC"),
        }

    def get_units_config(self) -> Dict[str, Any]:
        """Get units configuration.

        Returns:
            Dictionary with units settings.
        """
        units = self.get("default_settings", "units", default="metric")
        return self.get("units", units, default={})

    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as dictionary.

        Returns:
            Complete configuration dictionary.
        """
        return self._config.copy()


_global_config: Optional[Config] = None


def get_config(
    config_path: Optional[str] = None, env_path: Optional[str] = None
) -> Config:
    """Get global configuration instance.

    Creates singleton instance on first call.

    Args:
        config_path: Path to YAML configuration file.
        env_path: Path to .env file.

    Returns:
        Config instance.
    """
    global _global_config

    if _global_config is None:
        _global_config = Config(config_path=config_path, env_path=env_path)

    return _global_config


def reset_config():
    """Reset global configuration instance.

    Useful for testing or reloading configuration.
    """
    global _global_config
    _global_config = None


if __name__ == "__main__":
    print("Configuration module loaded successfully.")
    print(f"Config path: {Path('config/config.yaml').absolute()}")
    print(f"Env path: {Path('.env').absolute()}")
