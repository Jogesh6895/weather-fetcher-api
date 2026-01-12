# Development Guidelines for AI Agents

This document provides guidelines for AI agents working on this Weather Data Fetcher project.

## Project Overview

This is a modular weather data fetching application with the following key components:
- **Core weather fetchers**: Base abstract class and derived classes for current, historical, and forecasted weather
- **Utilities**: Config management, security, datetime, storage, visualization, logging, and error handling
- **CLI Interface**: Command-line tool with interactive and batch modes
- **REST API**: FastAPI-based web service
- **Web UI**: Modern frontend for weather data visualization

## Code Style and Conventions

### Python Style

- Use **4 spaces** for indentation (NO tabs)
- Follow PEP 8 style guide
- Maximum line length: 100 characters
- Use type hints for all function parameters and return values
- Use docstrings for all classes and public methods (Google style preferred)
- Private methods/variables should start with underscore: `_private_method`

### Module Organization

- Each module should have a single, well-defined purpose
- Keep functions focused and small (ideally < 50 lines)
- Use `__all__` to explicitly define public API
- Order imports: standard library, third-party, local

### Example Structure

```python
"""Module docstring explaining purpose."""

from typing import Optional, Dict, Any
import requests
from .utils import helper_function


class WeatherFetcher:
    """Brief class description.

    Longer description if needed.
    """

    def __init__(self, config: Dict[str, Any]) -> None:
        """Initialize the fetcher.

        Args:
            config: Configuration dictionary.
        """
        self.config = config

    def fetch_data(self, location: str) -> Dict[str, Any]:
        """Fetch weather data for a location.

        Args:
            location: Name of the location.

        Returns:
            Dictionary containing weather data.

        Raises:
            APIError: If API request fails.
        """
        response = requests.get(f"{self.config['api_url']}/weather", params={"q": location})
        return response.json()
```

## Security Guidelines

### CRITICAL: No Hardcoded Secrets

- **NEVER** commit API keys, passwords, or any sensitive data
- Always use environment variables or configuration files
- The `.env` file must be in `.gitignore`
- Only commit `.env.example` with placeholder values

### API Key Management

- Use the `src.utils.security` module for encryption/decryption
- Store encrypted API keys in files with `.key` extension
- Encryption keys should be stored separately from encrypted data
- Never log or print API keys in debug output

### Input Validation

- Always validate user input before making API calls
- Sanitize file paths to prevent directory traversal
- Validate configuration values on startup
- Use Pydantic models for API request/response validation

## Architecture Guidelines

### Base Class Pattern

All weather fetchers must inherit from `BaseWeatherFetcher`:

```python
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseWeatherFetcher(ABC):
    """Abstract base class for weather data fetchers."""

    @abstractmethod
    def get_api_data(self) -> Dict[str, Any]:
        """Fetch data from API.

        Returns:
            Dictionary containing weather data.
        """
        pass

    @abstractmethod
    def get_data_save_path(self) -> str:
        """Get the file path for saving data.

        Returns:
            File path string.
        """
        pass
```

### Configuration Management

- Use environment variables for sensitive data
- Use YAML files for non-sensitive configuration
- Configuration loading should be lazy (on first access)
- Provide sensible defaults for all configuration values

### Error Handling

- Use custom exceptions from `src.utils.exceptions`
- Never use bare `except:` clauses
- Log errors with appropriate severity levels
- Provide meaningful error messages to users

### Logging

- Use the configured logger from `src.utils.logger`
- Log at appropriate levels: DEBUG, INFO, WARNING, ERROR
- Include context in log messages (what, why, where)
- Don't log sensitive data (API keys, passwords)

## Testing Guidelines

### Unit Tests

- Test each function/class in isolation
- Use pytest for testing framework
- Mock external API calls
- Test both success and failure cases
- Aim for > 80% code coverage

### Integration Tests

- Test API endpoints with test client
- Test CLI with subprocess
- Test file I/O operations
- Test configuration loading

### Test Structure

```python
import pytest
from unittest.mock import Mock, patch
from src.weather_fetchers.current import CurrentWeatherFetcher


class TestCurrentWeatherFetcher:
    """Tests for CurrentWeatherFetcher class."""

    def test_init(self):
        """Test initialization."""
        config = {"api_key": "test_key"}
        fetcher = CurrentWeatherFetcher(config)
        assert fetcher.config == config

    @patch('requests.get')
    def test_fetch_data_success(self, mock_get):
        """Test successful data fetch."""
        mock_response = Mock()
        mock_response.json.return_value = {"temp": 20}
        mock_get.return_value = mock_response

        fetcher = CurrentWeatherFetcher({"api_url": "http://api.test"})
        result = fetcher.fetch_data("London")

        assert result == {"temp": 20}
```

## Documentation Guidelines

### Code Comments

- Add comments only when code is not self-explanatory
- Explain "why" not "what"
- Keep comments up-to-date with code changes

### Docstrings

- All public functions and classes must have docstrings
- Use Google style for docstrings
- Include Args, Returns, Raises sections as appropriate

### README Updates

- Update README when adding new features
- Include usage examples for new functionality
- Update installation instructions if dependencies change

## Development Workflow

### Before Making Changes

1. Read existing code in the area you're modifying
2. Follow existing patterns and conventions
3. Consider backward compatibility
4. Add tests for new functionality

### Making Changes

1. Create feature branch from main
2. Write tests first (TDD preferred)
3. Implement changes
4. Run tests and ensure they pass
5. Run linting and type checking
6. Update documentation

### After Making Changes

1. Run full test suite
2. Check for code quality (black, flake8, mypy)
3. Update CHANGELOG.md
4. Write commit messages following conventional commits

## Module-Specific Guidelines

### weather_fetchers/

- All fetchers must implement base class methods
- Handle API errors gracefully
- Cache responses when appropriate
- Respect rate limits

### utils/

- Keep utilities pure functions when possible
- Minimize external dependencies
- Provide clear error messages
- Document utility functions thoroughly

### api/

- Use FastAPI for all endpoints
- Provide OpenAPI documentation
- Implement proper error responses
- Add request validation with Pydantic

### frontend/

- Use modern HTML5/CSS3
- Implement responsive design
- Add loading states for async operations
- Handle errors gracefully in UI

## Common Pitfalls to Avoid

1. **Hardcoding values**: Always use configuration
2. **Ignoring errors**: Handle exceptions properly
3. **Blocking I/O in async code**: Use async/await appropriately
4. **Overly complex code**: Keep it simple and readable
5. **Not testing**: Write tests for everything
6. **Poor naming**: Use descriptive variable/function names
7. **Large functions**: Break down into smaller functions
8. **Missing documentation**: Document public APIs

## Code Review Checklist

- [ ] Code follows style guidelines
- [ ] No hardcoded secrets
- [ ] Proper error handling
- [ ] Type hints present
- [ ] Tests included and passing
- [ ] Documentation updated
- [ ] Security considerations addressed
- [ ] Performance implications considered
- [ ] Backward compatibility maintained

## When to Ask for Help

- If you're unsure about architectural decisions
- When adding significant new features
- If you encounter security concerns
- When dealing with complex refactoring
- If tests are unclear or missing

## References

- PEP 8: https://www.python.org/dev/peps/pep-0008/
- FastAPI Docs: https://fastapi.tiangolo.com/
- pytest Docs: https://docs.pytest.org/
- Google Python Style Guide: https://google.github.io/styleguide/pyguide.html
