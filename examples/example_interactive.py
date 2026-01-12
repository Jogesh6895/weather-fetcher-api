"""Example script for interactive mode."""

from src.main import main
import sys


if __name__ == "__main__":
    sys.argv = ["main", "--mode", "interactive", "--verbose"]
    main()
