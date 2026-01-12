"""Logging configuration for the weather application."""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional


def setup_logger(
    name: str,
    log_file: Optional[str] = None,
    log_level: str = "INFO",
    log_format: Optional[str] = None,
    max_bytes: int = 10485760,
    backup_count: int = 5,
) -> logging.Logger:
    """Setup and configure logger.

    Args:
        name: Logger name.
        log_file: Path to log file. If None, only console logging.
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        log_format: Format string for log messages.
        max_bytes: Maximum size of log file before rotation.
        backup_count: Number of backup log files to keep.

    Returns:
        Configured logger instance.
    """
    if log_format is None:
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))

    formatter = logging.Formatter(log_format)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
        )
        file_handler.setLevel(getattr(logging, log_level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """Get or create logger instance.

    This is a convenience function that uses default configuration.

    Args:
        name: Logger name.

    Returns:
        Logger instance.
    """
    from .config import get_config

    config = get_config()

    log_file = config.get("logging", "file", default="weather_app.log")
    log_level = config.get("logging", "level", default="INFO")
    log_format = config.get("logging", "format")
    max_bytes = config.get("logging", "max_bytes", default=10485760)
    backup_count = config.get("logging", "backup_count", default=5)

    return setup_logger(
        name=name,
        log_file=log_file,
        log_level=log_level,
        log_format=log_format,
        max_bytes=max_bytes,
        backup_count=backup_count,
    )


if __name__ == "__main__":
    print("Logging module loaded successfully.")
    logger = get_logger("test")
    logger.info("Logger configured successfully")
