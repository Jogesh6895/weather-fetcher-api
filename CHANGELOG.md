# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial release of Weather Fetcher API application
- Current weather data fetching from OpenWeatherMap API
- Historical weather data fetching (up to 5 days on free tier)
- Forecasted weather data fetching with configurable exclusions
- Secure API key management with encryption
- Modular architecture with base and derived classes
- Command-line interface (CLI) with multiple modes:
  - Interactive mode
  - Batch mode for current, historical, and forecasted weather
  - API key setup wizard
- REST API with FastAPI framework
  - Multiple endpoints for different weather modes
  - CORS support for frontend integration
  - Interactive API documentation (Swagger UI)
  - Health check endpoint
- Modern web UI with:
  - Mode selector (current/historical/forecast)
  - Form-based data entry
  - Real-time weather data display
  - Temperature trend visualization (canvas-based charts)
  - Responsive design for mobile/desktop
- Data storage with JSON export
- Matplotlib/Seaborn visualization capabilities
- Comprehensive error handling and logging
- Configuration management via:
  - YAML config files
  - Environment variables (.env)
  - Runtime parameter overrides
- Full code documentation and type hints
- Development guidelines (agents.md)

### Features
- Runtime mode switching via CLI parameters
- Multiple unit systems (metric, imperial, standard)
- Multi-language support (English, Hindi)
- Configurable data exclusions for forecasts
- Automatic timestamp generation for output files
- Rate limiting awareness
- Visualization generation (optional)

### Security
- Encrypted API key storage using Fernet
- No hardcoded secrets in codebase
- Proper error handling for sensitive data
- .gitignore configured to exclude secrets

### Documentation
- Comprehensive README with examples
- API documentation via FastAPI's auto-generated docs
- Development guidelines for AI agents
- Example usage scripts
- MIT License added to the repository

## [1.0.0] - 2026-01-12

### Added
- Complete rewrite of weather data fetching system
- Unified architecture from multiple existing implementations
- Named repository as "weather_fetcher_api" for SEO optimization
- Enhanced error handling and validation
- Modern Python 3.8+ type hints throughout
- FastAPI-based REST API (replacing Django)
- Modern responsive frontend (replacing basic HTML)
- Comprehensive logging configuration
- Testable modular design
- Docker-ready structure
