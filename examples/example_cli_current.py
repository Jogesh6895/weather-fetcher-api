"""Example script for CLI usage."""

from src.main import main
import sys


if __name__ == "__main__":
    sys.argv = [
        "main",
        "--mode",
        "current",
        "--location",
        "London",
        "--units",
        "metric",
        "--save",
    ]
    main()
