from src.utils.config import Config
import os
import pytest
from pathlib import Path

def test_default_config():
    config = Config()
    assert config.get("api", "base_url") == "https://api.openweathermap.org/data/2.5"
    assert config.get("location", "latitude") == 20.2910
    assert config.get("default_settings", "units") == "metric"

def test_env_override(monkeypatch):
    monkeypatch.setenv("OPENWEATHER_API_KEY", "test_key")
    monkeypatch.setenv("LATITUDE", "40.7128")
    
    config = Config()
    assert config.get_api_key() == "test_key"
    assert config.get("location", "latitude") == "40.7128"

def test_nested_get():
    config = Config()
    assert config.get("non", "existent", default="fallback") == "fallback"

def test_set_value():
    config = Config()
    config.set("custom", "val", value=123)
    assert config.get("custom", "val") == 123
