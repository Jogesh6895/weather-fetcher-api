"""FastAPI REST API for weather data."""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
from typing import Optional, List
from ..utils.config import get_config
from ..utils.logger import get_logger
from ..utils.exceptions import WeatherAppError, APIRequestError, RateLimitError
from ..weather_fetchers.current import CurrentWeatherFetcher
from ..weather_fetchers.historical import HistoricalWeatherFetcher
from ..weather_fetchers.forecast import ForecastWeatherFetcher


app = FastAPI(
    title="Weather Fetcher API",
    description="A comprehensive Python weather data fetcher CLI tool with REST API and web dashboard. Retrieve current weather, historical weather data, and weather forecasts from OpenWeatherMap API.",
    version="1.0.0",
)

config = get_config()
logger = get_logger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"
TEMPLATES_DIR = FRONTEND_DIR / "templates"

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.get("cors", "origins", default=["*"]),
    allow_credentials=config.get("cors", "allow_credentials", default=True),
    allow_methods=config.get(
        "cors", "allow_methods", default=["GET", "POST", "OPTIONS"]
    ),
    allow_headers=config.get("cors", "allow_headers", default=["*"]),
)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Weather Data API",
        "version": "1.0.0",
        "endpoints": {
            "ui": "/ui",
            "current_weather": "/api/weather/current",
            "historical_weather": "/api/weather/historical",
            "forecast_weather": "/api/weather/forecast",
            "health": "/health",
            "docs": "/docs",
        },
    }


@app.get("/ui")
async def ui():
    """Serve the frontend UI."""
    return templates.TemplateResponse("index.html", {"request": {}})


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "weather-api"}


@app.get("/api/weather/current")
async def get_current_weather(
    q: Optional[str] = Query(
        None, description="City name (e.g., 'London', 'New York')"
    ),
    units: Optional[str] = Query(None, description="Units: standard, metric, imperial"),
    lang: Optional[str] = Query(None, description="Language code (e.g., 'en', 'hi')"),
):
    """Get current weather for a location.

    Args:
        q: Location name.
        units: Temperature units.
        lang: Language code.

    Returns:
        Current weather data.

    Raises:
        HTTPException: If request fails.
    """
    try:
        fetcher = CurrentWeatherFetcher(location_name=q)

        if units:
            fetcher._params["units"] = units

        if lang:
            fetcher._params["lang"] = lang

        data = fetcher.get_api_data()
        logger.info(f"Current weather fetched for: {q}")
        return data

    except WeatherAppError as e:
        logger.error(f"Error fetching current weather: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/weather/historical")
async def get_historical_weather(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    dt: Optional[int] = Query(None, description="Unix timestamp for historical data"),
    days_back: int = Query(1, ge=1, le=5, description="Days back (1-5 for free tier)"),
    units: Optional[str] = Query(None, description="Units: standard, metric, imperial"),
    lang: Optional[str] = Query(None, description="Language code"),
):
    """Get historical weather data.

    Args:
        lat: Latitude.
        lon: Longitude.
        dt: Unix timestamp (optional).
        days_back: Number of days back.
        units: Temperature units.
        lang: Language code.

    Returns:
        Historical weather data.

    Raises:
        HTTPException: If request fails.
    """
    try:
        fetcher = HistoricalWeatherFetcher(days_back=days_back)

        if dt:
            fetcher._params["dt"] = dt

        if units:
            fetcher._params["units"] = units

        if lang:
            fetcher._params["lang"] = lang

        data = fetcher.get_api_data()
        logger.info(f"Historical weather fetched for: {lat}, {lon}")
        return data

    except RateLimitError as e:
        logger.error(f"Rate limit exceeded: {e}")
        raise HTTPException(status_code=429, detail=str(e))
    except WeatherAppError as e:
        logger.error(f"Error fetching historical weather: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/weather/forecast")
async def get_forecast_weather(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    exclude: Optional[str] = Query(
        None,
        description="Comma-separated blocks to exclude (current, minutely, hourly, daily, alerts)",
    ),
    units: Optional[str] = Query(None, description="Units: standard, metric, imperial"),
    lang: Optional[str] = Query(None, description="Language code"),
):
    """Get weather forecast data.

    Args:
        lat: Latitude.
        lon: Longitude.
        exclude: Data blocks to exclude.
        units: Temperature units.
        lang: Language code.

    Returns:
        Forecast weather data.

    Raises:
        HTTPException: If request fails.
    """
    try:
        exclude_list = [item.strip() for item in exclude.split(",")] if exclude else []

        fetcher = ForecastWeatherFetcher(exclude=exclude_list)

        if units:
            fetcher._params["units"] = units

        if lang:
            fetcher._params["lang"] = lang

        data = fetcher.get_api_data()
        logger.info(f"Forecast weather fetched for: {lat}, {lon}")
        return data

    except RateLimitError as e:
        logger.error(f"Rate limit exceeded: {e}")
        raise HTTPException(status_code=429, detail=str(e))
    except WeatherAppError as e:
        logger.error(f"Error fetching forecast weather: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


def run_server(
    host: str = "0.0.0.0",
    port: int = 8000,
    reload: bool = False,
):
    """Run FastAPI server.

    Args:
        host: Host address to bind to.
        port: Port to listen on.
        reload: Enable auto-reload for development.
    """
    import uvicorn

    logger.info(f"Starting server on {host}:{port}")
    logger.info(f"UI available at: http://{host}:{port}/ui")
    logger.info(f"API docs available at: http://{host}:{port}/docs")

    uvicorn.run(
        "src.api.main:app",
        host=host,
        port=port,
        reload=reload,
    )


if __name__ == "__main__":
    import sys

    reload_flag = "--reload" in sys.argv

    run_server(reload=reload_flag)
