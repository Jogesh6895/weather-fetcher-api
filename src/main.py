"""Main CLI entry point for Weather Data Fetcher application."""

import argparse
import sys
from typing import Optional
from ..utils.config import get_config
from ..utils.logger import get_logger
from ..utils.exceptions import WeatherAppError
from ..utils.security import setup_api_key
from ..utils.storage import DataStorage
from ..utils.visualization import WeatherVisualizer
from ..weather_fetchers.current import CurrentWeatherFetcher
from ..weather_fetchers.historical import HistoricalWeatherFetcher
from ..weather_fetchers.forecast import ForecastWeatherFetcher


def create_parser() -> argparse.ArgumentParser:
    """Create and configure argument parser.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        description="Weather Data Fetcher - Fetch current, historical, and forecasted weather data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python -m src.main --mode interactive

  # Current weather for specific city
  python -m src.main --mode current --location "London" --units metric

  # Historical weather
  python -m src.main --mode historical --days-back 1 --visualize

  # Weather forecast
  python -m src.main --mode forecast --days 5 --exclude minutely,hourly

  # Setup API key
  python -m src.main --setup-api-key
        """,
    )

    subparsers = parser.add_subparsers(
        dest="mode", help="Weather fetch mode", required=True
    )

    current_parser = subparsers.add_parser("current", help="Fetch current weather")
    current_parser.add_argument(
        "--location", "-l", help="Location name (city name, e.g., 'New York')"
    )
    current_parser.add_argument(
        "--units",
        "-u",
        choices=["standard", "metric", "imperial"],
        default=None,
        help="Temperature units (default: from config)",
    )
    current_parser.add_argument(
        "--language",
        "-lang",
        choices=["en", "hi"],
        default=None,
        help="Language code (default: from config)",
    )
    current_parser.add_argument(
        "--save", "-s", action="store_true", help="Save data to file"
    )
    current_parser.add_argument("--output", "-o", help="Custom output file path")

    historical_parser = subparsers.add_parser(
        "historical", help="Fetch historical weather"
    )
    historical_parser.add_argument(
        "--days-back",
        "-d",
        type=int,
        default=1,
        help="Number of days back (1-5, default: 1)",
    )
    historical_parser.add_argument(
        "--units",
        "-u",
        choices=["standard", "metric", "imperial"],
        default=None,
        help="Temperature units (default: from config)",
    )
    historical_parser.add_argument(
        "--visualize", "-v", action="store_true", help="Generate visualization"
    )
    historical_parser.add_argument(
        "--save", "-s", action="store_true", help="Save data to file"
    )

    forecast_parser = subparsers.add_parser("forecast", help="Fetch weather forecast")
    forecast_parser.add_argument(
        "--days", type=int, default=5, help="Number of forecast days (default: 5)"
    )
    forecast_parser.add_argument(
        "--exclude",
        "-e",
        help="Comma-separated list of data blocks to exclude "
        "(current, minutely, hourly, daily, alerts)",
    )
    forecast_parser.add_argument(
        "--units",
        "-u",
        choices=["standard", "metric", "imperial"],
        default=None,
        help="Temperature units (default: from config)",
    )
    forecast_parser.add_argument(
        "--visualize", "-v", action="store_true", help="Generate visualization"
    )
    forecast_parser.add_argument(
        "--save", "-s", action="store_true", help="Save data to file"
    )

    interactive_parser = subparsers.add_parser("interactive", help="Interactive mode")
    interactive_parser.add_argument(
        "--visualize",
        "-v",
        action="store_true",
        help="Generate visualizations in interactive mode",
    )

    parser.add_argument(
        "--setup-api-key", action="store_true", help="Setup API key (encrypt and save)"
    )

    parser.add_argument("--config", "-c", help="Path to configuration file")

    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")

    parser.add_argument(
        "--version", action="version", version="Weather Data Fetcher 1.0.0"
    )

    return parser


def fetch_current_weather(args) -> int:
    """Fetch current weather data.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    logger = get_logger(__name__)

    try:
        fetcher = CurrentWeatherFetcher(location_name=args.location)

        if args.units:
            fetcher._params["units"] = args.units

        if args.language:
            fetcher._params["lang"] = args.language

        data = fetcher.get_api_data()
        summary = fetcher.get_formatted_summary()

        print("\n" + "=" * 50)
        print(summary)
        print("=" * 50 + "\n")

        if args.save:
            filepath = fetcher.save_data(data)
            print(f"Data saved to: {filepath}")

        return 0

    except WeatherAppError as e:
        logger.error(f"Error: {e}")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return 1


def fetch_historical_weather(args) -> int:
    """Fetch historical weather data.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    logger = get_logger(__name__)

    try:
        fetcher = HistoricalWeatherFetcher(days_back=args.days_back)

        if args.units:
            fetcher._params["units"] = args.units

        data = fetcher.get_api_data()
        summary = fetcher.get_formatted_summary()

        print("\n" + "=" * 50)
        print(summary)
        print("=" * 50 + "\n")

        if args.save:
            filepath = fetcher.save_data(data)
            print(f"Data saved to: {filepath}")

        if args.visualize:
            visualizer = WeatherVisualizer()
            visualizer.plot_hourly_data(data, data_type="hourly", show=True)

        return 0

    except WeatherAppError as e:
        logger.error(f"Error: {e}")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return 1


def fetch_forecast_weather(args) -> int:
    """Fetch forecast weather data.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    logger = get_logger(__name__)

    try:
        exclude_list = []
        if args.exclude:
            exclude_list = [item.strip() for item in args.exclude.split(",")]

        fetcher = ForecastWeatherFetcher(exclude=exclude_list)

        if args.units:
            fetcher._params["units"] = args.units

        data = fetcher.get_api_data()
        summary = fetcher.get_formatted_summary()

        print("\n" + "=" * 50)
        print(summary)
        print("=" * 50 + "\n")

        if args.save:
            filepath = fetcher.save_data(data)
            print(f"Data saved to: {filepath}")

        if args.visualize:
            visualizer = WeatherVisualizer()
            if "hourly" not in exclude_list:
                visualizer.plot_hourly_data(data, data_type="hourly", show=True)

        return 0

    except WeatherAppError as e:
        logger.error(f"Error: {e}")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return 1


def interactive_mode(args) -> int:
    """Run application in interactive mode.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    logger = get_logger(__name__)
    storage = DataStorage()
    visualizer = WeatherVisualizer() if args.visualize else None

    print("\n" + "=" * 50)
    print("Weather Data Fetcher - Interactive Mode")
    print("=" * 50)
    print("\nAvailable modes:")
    print("  1. Current Weather")
    print("  2. Historical Weather")
    print("  3. Weather Forecast")
    print("  q. Quit")
    print()

    try:
        while True:
            choice = input("Select mode (1-3, q to quit): ").strip().lower()

            if choice == "q":
                print("\nGoodbye!")
                return 0

            elif choice == "1":
                location = input("Enter location name: ").strip()
                if not location:
                    print("Invalid location. Please try again.")
                    continue

                try:
                    fetcher = CurrentWeatherFetcher(location_name=location)
                    data = fetcher.get_api_data()
                    print("\n" + fetcher.get_formatted_summary() + "\n")

                    save = input("Save data? (y/n): ").strip().lower()
                    if save == "y":
                        filepath = fetcher.save_data(data)
                        print(f"Data saved to: {filepath}")

                except Exception as e:
                    print(f"Error: {e}")

            elif choice == "2":
                try:
                    days = int(input("Enter days back (1-5): "))
                    if days < 1 or days > 5:
                        print("Invalid days. Please enter 1-5.")
                        continue

                    fetcher = HistoricalWeatherFetcher(days_back=days)
                    data = fetcher.get_api_data()
                    print("\n" + fetcher.get_formatted_summary() + "\n")

                    save = input("Save data? (y/n): ").strip().lower()
                    if save == "y":
                        filepath = fetcher.save_data(data)
                        print(f"Data saved to: {filepath}")

                    if visualizer:
                        viz = input("Generate visualization? (y/n): ").strip().lower()
                        if viz == "y":
                            visualizer.plot_hourly_data(
                                data, data_type="hourly", show=True
                            )

                except ValueError:
                    print("Invalid input. Please enter a number.")
                except Exception as e:
                    print(f"Error: {e}")

            elif choice == "3":
                try:
                    exclude_input = input(
                        "Exclude data blocks (current, minutely, hourly, daily, alerts, "
                        "comma-separated, or press Enter for none): "
                    ).strip()

                    exclude = (
                        [item.strip() for item in exclude_input.split(",")]
                        if exclude_input
                        else []
                    )

                    fetcher = ForecastWeatherFetcher(exclude=exclude)
                    data = fetcher.get_api_data()
                    print("\n" + fetcher.get_formatted_summary() + "\n")

                    save = input("Save data? (y/n): ").strip().lower()
                    if save == "y":
                        filepath = fetcher.save_data(data)
                        print(f"Data saved to: {filepath}")

                    if visualizer and "hourly" not in exclude:
                        viz = input("Generate visualization? (y/n): ").strip().lower()
                        if viz == "y":
                            visualizer.plot_hourly_data(
                                data, data_type="hourly", show=True
                            )

                except Exception as e:
                    print(f"Error: {e}")

            else:
                print("Invalid choice. Please select 1-3 or q to quit.")

    except KeyboardInterrupt:
        print("\n\nGoodbye!")
        return 0


def setup_api_key_interactive() -> int:
    """Setup API key in interactive mode.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    logger = get_logger(__name__)

    print("\n" + "=" * 50)
    print("API Key Setup")
    print("=" * 50)

    try:
        api_key = input("Enter your OpenWeatherMap API key: ").strip()

        if not api_key:
            print("API key cannot be empty.")
            return 1

        security_manager = setup_api_key(api_key)

        print("\nAPI key encrypted and saved successfully!")
        print(f"Encryption key: {security_manager.encryption_key_path}")
        print(f"Encrypted API key: {Path('.encrypted_api.key').absolute()}")
        print("\nYou can now use the application.")

        return 0

    except Exception as e:
        logger.error(f"Failed to setup API key: {e}")
        print(f"\nError: {e}")
        return 1


def main():
    """Main entry point for CLI application."""
    parser = create_parser()

    if "--setup-api-key" in sys.argv:
        return setup_api_key_interactive()

    args = parser.parse_args()

    if args.verbose:
        from ..utils.logger import setup_logger

        setup_logger(__name__, log_level="DEBUG", log_file=None)

    mode_handlers = {
        "current": fetch_current_weather,
        "historical": fetch_historical_weather,
        "forecast": fetch_forecast_weather,
        "interactive": interactive_mode,
    }

    handler = mode_handlers.get(args.mode)
    if handler:
        return handler(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
