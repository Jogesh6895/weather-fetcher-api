"""Data storage utilities for saving weather data."""

import json
from pathlib import Path
from typing import Any, Dict, Optional
from .exceptions import StorageError
from .datetime_utils import get_current_datetime_string
from .logger import get_logger


class DataStorage:
    """Handles storage of weather data to files."""

    def __init__(self, output_directory: Optional[str] = None):
        """Initialize DataStorage.

        Args:
            output_directory: Directory to save output files.
                If None, uses default from configuration.
        """
        from .config import get_config

        config = get_config()

        if output_directory is None:
            output_directory = config.get("output", "directory", default="outputs")

        self.output_directory = Path(output_directory)
        self.file_format = config.get("output", "file_format", default="json")
        self.timestamp_format = config.get(
            "output", "timestamp_format", default="%d_%b_%Y_%H_%M_%S"
        )
        self.logger = get_logger(__name__)

        self._ensure_output_directory()

    def _ensure_output_directory(self):
        """Ensure output directory exists."""
        try:
            self.output_directory.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            self.logger.error(f"Failed to create output directory: {e}")
            raise StorageError(f"Failed to create output directory: {e}")

    def save_json(
        self,
        data: Any,
        filename: Optional[str] = None,
        subdirectory: Optional[str] = None,
    ) -> str:
        """Save data to JSON file.

        Args:
            data: Data to save (must be JSON serializable).
            filename: Optional custom filename.
                If None, generates with timestamp.
            subdirectory: Optional subdirectory within output directory.

        Returns:
            Path to saved file.

        Raises:
            StorageError: If saving fails.
        """
        try:
            output_path = self.output_directory

            if subdirectory:
                output_path = output_path / subdirectory
                output_path.mkdir(parents=True, exist_ok=True)

            if filename is None:
                timestamp = get_current_datetime_string(self.timestamp_format)
                filename = f"weather_data_{timestamp}.json"

            filepath = output_path / filename

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)

            self.logger.info(f"Data saved to {filepath}")
            return str(filepath)

        except TypeError as e:
            self.logger.error(f"Data is not JSON serializable: {e}")
            raise StorageError(f"Data is not JSON serializable: {e}")
        except (IOError, OSError) as e:
            self.logger.error(f"Failed to write file: {e}")
            raise StorageError(f"Failed to write file: {e}")

    def load_json(self, filepath: str) -> Dict[str, Any]:
        """Load JSON data from file.

        Args:
            filepath: Path to JSON file.

        Returns:
            Dictionary with loaded data.

        Raises:
            StorageError: If loading fails.
        """
        try:
            file_path = Path(filepath)

            if not file_path.exists():
                raise StorageError(f"File not found: {filepath}")

            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.logger.info(f"Data loaded from {filepath}")
            return data

        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in file: {e}")
            raise StorageError(f"Invalid JSON in file: {e}")
        except (IOError, OSError) as e:
            self.logger.error(f"Failed to read file: {e}")
            raise StorageError(f"Failed to read file: {e}")

    def ensure_output_folders(self, folders: list):
        """Ensure all output folders exist.

        Args:
            folders: List of folder paths to create.
        """
        for folder in folders:
            folder_path = self.output_directory / folder
            try:
                folder_path.mkdir(parents=True, exist_ok=True)
                self.logger.debug(f"Ensured folder exists: {folder_path}")
            except Exception as e:
                self.logger.warning(f"Failed to create folder {folder}: {e}")

    def list_output_files(
        self, pattern: str = "*.json", subdirectory: Optional[str] = None
    ) -> list:
        """List output files matching pattern.

        Args:
            pattern: Glob pattern to match files.
            subdirectory: Optional subdirectory to search.

        Returns:
            List of file paths.
        """
        search_path = self.output_directory

        if subdirectory:
            search_path = search_path / subdirectory

        return [str(p) for p in search_path.glob(pattern)]

    def delete_output_file(self, filepath: str):
        """Delete an output file.

        Args:
            filepath: Path to file to delete.

        Raises:
            StorageError: If deletion fails.
        """
        try:
            file_path = Path(filepath)
            if file_path.exists():
                file_path.unlink()
                self.logger.info(f"Deleted file: {filepath}")
        except Exception as e:
            self.logger.error(f"Failed to delete file {filepath}: {e}")
            raise StorageError(f"Failed to delete file: {e}")


if __name__ == "__main__":
    print("Storage module loaded successfully.")
    storage = DataStorage()
    storage.save_json({"test": "data", "number": 123}, filename="test.json")
