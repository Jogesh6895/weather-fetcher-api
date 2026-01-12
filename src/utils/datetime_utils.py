"""Date and time utility functions."""

from datetime import datetime, timedelta
from typing import Optional
from pytz import timezone


def get_current_datetime_string(
    format_string: str = "%d_%b_%Y_%H_%M_%S",
    tz_str: str = "Asia/Kolkata",
) -> str:
    """Get current date and time as formatted string.

    Args:
        format_string: Format string for datetime.
            Default: "%d_%b_%Y_%H_%M_%S"
        tz_str: Timezone string. Default: "Asia/Kolkata"

    Returns:
        Formatted datetime string.
    """
    tz = timezone(tz_str)
    current_dt = datetime.now(tz)
    return current_dt.strftime(format_string)


def get_datetime_obj_from_timestamp(timestamp: float, tz_str: str = "UTC") -> datetime:
    """Convert Unix timestamp to datetime object.

    Args:
        timestamp: Unix timestamp.
        tz_str: Timezone string. Default: "UTC"

    Returns:
        Datetime object.
    """
    tz = timezone(tz_str)
    return datetime.fromtimestamp(timestamp, tz=tz)


def get_timestamp_from_datetime(dt: datetime) -> int:
    """Convert datetime object to Unix timestamp.

    Args:
        dt: Datetime object.

    Returns:
        Unix timestamp as integer.
    """
    return int(dt.timestamp())


def get_datetime_string_from_datetime_object(
    datetime_obj: datetime, option: str = "dt_tm"
) -> str:
    """Format datetime object as string based on option.

    Args:
        datetime_obj: Datetime object to format.
        option: Format option.
            - "dt_tm": Date and time (default)
            - "dt": Date only
            - "tm": Time only

    Returns:
        Formatted datetime string.

    Raises:
        ValueError: If invalid option provided.
    """
    if option == "dt_tm":
        return datetime_obj.strftime("%d_%b_%Y_%H_%M_%S")
    elif option == "dt":
        return datetime_obj.strftime("%d_%b_%Y")
    elif option == "tm":
        return datetime_obj.strftime("%H_%M_%S")
    else:
        raise ValueError(f"Invalid option '{option}'. Use 'dt_tm', 'dt', or 'tm'.")


def get_days_before_timestamp(days: int = 1, tz_str: str = "Asia/Kolkata") -> int:
    """Get timestamp for N days before current time.

    Args:
        days: Number of days before current time. Default: 1
        tz_str: Timezone string. Default: "Asia/Kolkata"

    Returns:
        Unix timestamp for N days ago.
    """
    tz = timezone(tz_str)
    current_dt = datetime.now(tz)
    past_dt = current_dt - timedelta(days=days)
    return get_timestamp_from_datetime(past_dt)


def parse_datetime_string(
    datetime_str: str, format_string: str = "%d_%b_%Y_%H_%M_%S"
) -> datetime:
    """Parse datetime string to datetime object.

    Args:
        datetime_str: Datetime string to parse.
        format_string: Format string for parsing.

    Returns:
        Datetime object.

    Raises:
        ValueError: If parsing fails.
    """
    return datetime.strptime(datetime_str, format_string)


if __name__ == "__main__":
    print("Testing datetime utilities...")
    print(f"Current datetime: {get_current_datetime_string()}")
    print(f"Current date: {get_current_datetime_string('%d_%b_%Y')}")
    print(f"1 day ago timestamp: {get_days_before_timestamp(days=1)}")
