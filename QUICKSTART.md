# Quick Start Guide

This guide will help you get started with the Weather Fetcher API application in minutes.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- OpenWeatherMap API key (free at https://openweathermap.org/api)

## Installation

1. **Clone or navigate to the project directory:**
```bash
cd weather_fetcher_api
```

2. **Create and activate virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Configuration

4. **Copy and configure environment variables:**
```bash
cp .env.example .env
```

5. **Edit `.env` file and add your API key:**
```env
OPENWEATHER_API_KEY=your_actual_api_key_here
```

## Usage Examples

### CLI Mode

**Current Weather:**
```bash
python -m src.main --mode current --location "London" --units metric --save
```

**Historical Weather:**
```bash
python -m src.main --mode historical --days-back 1 --visualize --save
```

**Weather Forecast:**
```bash
python -m src.main --mode forecast --days 5 --exclude minutely,hourly --save
```

**Interactive Mode:**
```bash
python -m src.main --mode interactive
```

**Setup API Key (Interactive):**
```bash
python -m src.main --setup-api-key
```

### API Server Mode

**Start the API server:**
```bash
python -m src.api.main
```

**Access the API:**
- Web UI: http://localhost:8000/ui
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

**API Endpoints:**
- Current Weather: GET /api/weather/current?q=London
- Historical Weather: GET /api/weather/historical?lat=20.29&lon=85.84&days_back=1
- Forecast: GET /api/weather/forecast?lat=20.29&lon=85.84

### Using Example Scripts

**Run CLI example:**
```bash
python examples/example_cli_current.py
```

**Run interactive example:**
```bash
python examples/example_interactive.py
```

## Mode Switching

### Runtime Mode Switching via CLI

You can switch between modes using different commands:

```bash
# Start in interactive mode
python -m src.main --mode interactive

# Switch to current weather batch mode
python -m src.main --mode current --location "Paris"

# Switch to historical mode
python -m src.main --mode historical --days-back 2

# Switch to forecast mode
python -m src.main --mode forecast --days 7
```

### Runtime Mode Switching via API

Call different endpoints to switch modes:

```bash
# Current weather
curl http://localhost:8000/api/weather/current?q=New York

# Historical weather
curl "http://localhost:8000/api/weather/historical?lat=40.71&lon=-74.01&days_back=1"

# Weather forecast
curl "http://localhost:8000/api/weather/forecast?lat=40.71&lon=-74.01"
```

### Mode Configuration Overrides

**Via Environment Variables:**
```bash
# Set mode via environment
MODE=forecast python -m src.main --mode batch
```

**Via Configuration File:**
Edit `config/config.yaml` to change default settings:
```yaml
default_settings:
  units: "metric"
  language: "english"
  exclude: "minutely"
```

## Output

All weather data is saved to the `outputs/` directory with timestamps:
- `Current/current_weather.json`
- `Historical/historical_1days.json`
- `Forecast/forecast.json`

## Troubleshooting

### API Key Not Found
**Error:** `API key not found`

**Solution:**
1. Run: `python -m src.main --setup-api-key`
2. Or set `OPENWEATHER_API_KEY` in `.env` file

### Invalid Location
**Error:** `Invalid location or data not found`

**Solution:**
1. Check spelling of city name
2. Use coordinates instead: `--lat 20.29 --lon 85.84`

### Rate Limit Exceeded
**Error:** `API rate limit exceeded`

**Solution:**
1. Wait before making more requests
2. Consider upgrading your OpenWeatherMap plan

## Next Steps

- Explore the API documentation at `/docs` endpoint
- Customize the configuration in `config/config.yaml`
- Modify the frontend UI in `frontend/` directory
- Add custom weather fetchers by extending `BaseWeatherFetcher`

## Support

For issues or questions:
- Check the README.md for detailed documentation
- Review agents.md for development guidelines
- Open an issue on the project repository

Enjoy using the Weather Fetcher API!
