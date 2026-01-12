import pytest
import requests_mock
from src.weather_fetchers.current import CurrentWeatherFetcher
from src.utils.config import Config

def test_current_weather_fetcher_request():
    config = Config()
    fetcher = CurrentWeatherFetcher(config=config, api_key="test_key", location_name="Bhubaneswar")
    
    with requests_mock.Mocker() as m:
        m.get("https://api.openweathermap.org/data/2.5/weather", json={
            "name": "Bhubaneswar",
            "main": {"temp": 25.5, "humidity": 60},
            "weather": [{"main": "Clear"}],
            "wind": {"speed": 5.0}
        })
        
        data = fetcher.get_api_data()
        assert data["name"] == "Bhubaneswar"
        assert data["main"]["temp"] == 25.5
        assert fetcher.get_temperature() == 25.5

def test_formatted_summary():
    config = Config()
    fetcher = CurrentWeatherFetcher(config=config, api_key="test_key", location_name="Bhubaneswar")
    
    with requests_mock.Mocker() as m:
        m.get("https://api.openweathermap.org/data/2.5/weather", json={
            "name": "Bhubaneswar",
            "main": {"temp": 25.5, "humidity": 60},
            "weather": [{"main": "Clear"}],
            "wind": {"speed": 5.0}
        })
        
        summary = fetcher.get_formatted_summary()
        assert "Bhubaneswar" in summary
        assert "25.5°C" in summary
        assert "Clear" in summary
