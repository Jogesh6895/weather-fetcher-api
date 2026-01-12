"""Visualization utilities for weather data."""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from typing import List, Dict, Any, Optional
from pathlib import Path
from .exceptions import VisualizationError
from .logger import get_logger


class WeatherVisualizer:
    """Handles visualization of weather data."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize WeatherVisualizer.

        Args:
            config: Configuration dictionary for visualization settings.
                If None, uses default configuration.
        """
        from .config import get_config

        config_obj = get_config()
        viz_config = config_obj.get("visualization", default={})

        self.figure_size = tuple(viz_config.get("figure_size", [12, 6]))
        self.style = viz_config.get("style", "darkgrid")
        self.show_grid = viz_config.get("show_grid", True)
        self.enabled = viz_config.get("enabled", True)
        self.logger = get_logger(__name__)

        sns.set_style(self.style)

    def plot_temperature_trend(
        self,
        timestamps: List[float],
        temperatures: List[float],
        title: str = "Temperature Trend",
        xlabel: str = "Time",
        ylabel: str = "Temperature (°C)",
        save_path: Optional[str] = None,
        show: bool = True,
    ):
        """Plot temperature trend over time.

        Args:
            timestamps: List of Unix timestamps.
            temperatures: List of temperature values.
            title: Plot title.
            xlabel: X-axis label.
            ylabel: Y-axis label.
            save_path: Optional path to save the plot.
            show: Whether to display the plot.

        Raises:
            VisualizationError: If plotting fails.
        """
        if not self.enabled:
            self.logger.debug("Visualization is disabled")
            return

        try:
            from .datetime_utils import (
                get_datetime_obj_from_timestamp,
                get_datetime_string_from_datetime_object,
            )

            datetime_strings = [
                get_datetime_string_from_datetime_object(
                    get_datetime_obj_from_timestamp(ts), option="dt_tm"
                )
                for ts in timestamps
            ]

            df = pd.DataFrame(
                {"datetime": datetime_strings, "temperature": temperatures}
            )

            plt.figure(figsize=self.figure_size)
            ax = sns.lineplot(
                data=df,
                x="datetime",
                y="temperature",
                marker="o",
                linewidth=2,
            )

            ax.set_title(title, fontsize=14, fontweight="bold")
            ax.set_xlabel(xlabel, fontsize=12)
            ax.set_ylabel(ylabel, fontsize=12)

            if self.show_grid:
                ax.grid(True, linestyle="--", alpha=0.6)

            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()

            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches="tight")
                self.logger.info(f"Plot saved to {save_path}")

            if show:
                plt.show()
            else:
                plt.close()

        except Exception as e:
            self.logger.error(f"Failed to create plot: {e}")
            raise VisualizationError(f"Failed to create plot: {e}")

    def plot_hourly_data(
        self,
        weather_data: Dict[str, Any],
        data_type: str = "hourly",
        save_path: Optional[str] = None,
        show: bool = True,
    ):
        """Plot hourly weather data from API response.

        Args:
            weather_data: Weather data dictionary from API.
            data_type: Type of data to plot ('hourly', 'daily').
            save_path: Optional path to save the plot.
            show: Whether to display the plot.

        Raises:
            VisualizationError: If plotting fails.
        """
        if not self.enabled:
            self.logger.debug("Visualization is disabled")
            return

        try:
            data_list = weather_data.get(data_type, [])

            if not data_list:
                self.logger.warning(f"No {data_type} data found in weather data")
                return

            from .datetime_utils import (
                get_datetime_obj_from_timestamp,
                get_datetime_string_from_datetime_object,
            )

            timestamps = [item.get("dt", 0) for item in data_list]
            temperatures = [item.get("temp", 0) for item in data_list]

            title = f"{data_type.capitalize()} Temperature Trend"

            datetime_strings = [
                get_datetime_string_from_datetime_object(
                    get_datetime_obj_from_timestamp(ts), option="dt_tm"
                )
                for ts in timestamps
            ]

            if datetime_strings:
                title += f": {datetime_strings[0]} - {datetime_strings[-1]}"

            self.plot_temperature_trend(
                timestamps=timestamps,
                temperatures=temperatures,
                title=title,
                save_path=save_path,
                show=show,
            )

        except Exception as e:
            self.logger.error(f"Failed to plot {data_type} data: {e}")
            raise VisualizationError(f"Failed to plot {data_type} data: {e}")

    def plot_comparison(
        self,
        data_series: List[Dict[str, Any]],
        title: str = "Weather Data Comparison",
        xlabel: str = "Time",
        ylabel: str = "Temperature (°C)",
        save_path: Optional[str] = None,
        show: bool = True,
    ):
        """Plot multiple data series for comparison.

        Args:
            data_series: List of dictionaries with 'timestamps' and 'values' keys.
            title: Plot title.
            xlabel: X-axis label.
            ylabel: Y-axis label.
            save_path: Optional path to save the plot.
            show: Whether to display the plot.

        Raises:
            VisualizationError: If plotting fails.
        """
        if not self.enabled:
            self.logger.debug("Visualization is disabled")
            return

        try:
            from .datetime_utils import (
                get_datetime_obj_from_timestamp,
                get_datetime_string_from_datetime_object,
            )

            plt.figure(figsize=self.figure_size)

            for i, series in enumerate(data_series):
                timestamps = series.get("timestamps", [])
                values = series.get("values", [])
                label = series.get("label", f"Series {i + 1}")

                datetime_strings = [
                    get_datetime_string_from_datetime_object(
                        get_datetime_obj_from_timestamp(ts), option="dt_tm"
                    )
                    for ts in timestamps
                ]

                sns.lineplot(
                    x=datetime_strings,
                    y=values,
                    label=label,
                    marker="o",
                    linewidth=2,
                )

            plt.title(title, fontsize=14, fontweight="bold")
            plt.xlabel(xlabel, fontsize=12)
            plt.ylabel(ylabel, fontsize=12)

            if self.show_grid:
                plt.grid(True, linestyle="--", alpha=0.6)

            plt.xticks(rotation=45, ha="right")
            plt.legend()
            plt.tight_layout()

            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches="tight")
                self.logger.info(f"Comparison plot saved to {save_path}")

            if show:
                plt.show()
            else:
                plt.close()

        except Exception as e:
            self.logger.error(f"Failed to create comparison plot: {e}")
            raise VisualizationError(f"Failed to create comparison plot: {e}")


if __name__ == "__main__":
    print("Visualization module loaded successfully.")
