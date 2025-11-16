# Contributing to MyHealthData

Thank you for your interest in contributing to MyHealthData! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Code Standards](#code-standards)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)
- [Reporting Issues](#reporting-issues)

## Code of Conduct

This project follows a simple code of conduct:

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect different viewpoints and experiences

## Getting Started

### Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher (for database features)
- Git
- A Garmin Connect account
- A MyFitnessPal account (optional)

### Fork and Clone

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/MyHealthData.git
   cd MyHealthData
   ```
3. Add the upstream repository:
   ```bash
   git remote add upstream https://github.com/basjes1977/MyHealthData.git
   ```

## Development Setup

### 1. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies

```bash
# Install production dependencies
pip install -r requirements.txt

# Install development dependencies (when available)
# pip install -r requirements-dev.txt
```

### 3. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your actual credentials
# IMPORTANT: Never commit your .env file!
```

### 4. Set Up Database (Optional)

If you want to test database functionality:

```bash
# Create PostgreSQL database
createdb garmin

# Run schema
psql -d garmin -f garmin_sql_schema.sql
```

## Code Standards

### Python Style

- Follow [PEP 8](https://pep8.org/) style guide
- Use 4 spaces for indentation (no tabs)
- Maximum line length: 100 characters
- Use descriptive variable names

### Code Quality

- **Type Hints**: Add type hints to all function signatures
  ```python
  def fetch_data(api: Garmin, days: int = 7) -> List[Dict[str, Any]]:
      pass
  ```

- **Docstrings**: Use Google-style docstrings for all public functions
  ```python
  def fetch_garmin_data(api: Garmin, days: int = 7) -> List[Dict[str, Any]]:
      """
      Fetch Garmin daily summary data.

      Args:
          api: Authenticated Garmin API instance
          days: Number of days to fetch (default: 7)

      Returns:
          List of daily summary dictionaries

      Raises:
          GarminConnectAuthenticationError: If authentication fails
          ConnectionError: If unable to connect to Garmin servers
      """
  ```

- **Error Handling**: Always handle exceptions appropriately
  ```python
  try:
      data = api.get_stats(date)
  except GarminConnectAuthenticationError:
      logger.error("Authentication failed")
      raise
  except Exception as e:
      logger.warning(f"Failed to fetch data for {date}: {e}")
      return None
  ```

### Security

- **Never** commit credentials, API keys, or sensitive data
- **Never** commit `.settings.py`, `.env`, or data files (`.json`)
- Use environment variables for all sensitive configuration
- Review changes before committing to ensure no secrets are included

### Code Organization

- Keep functions small and focused (under 50 lines when possible)
- Use meaningful function and variable names
- Separate concerns (data fetching, processing, storage)
- Avoid global variables
- Use constants for magic numbers and strings

## Testing

### Running Tests

When tests are available:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_garmin.py

# Run with verbose output
pytest -v
```

### Writing Tests

- Write tests for all new functionality
- Aim for at least 80% code coverage
- Use pytest fixtures for common test setup
- Mock external API calls

Example test:

```python
import pytest
from unittest.mock import Mock, patch
from src.data_sources.garmin import fetch_garmin_data

@patch('src.data_sources.garmin.Garmin')
def test_fetch_garmin_data(mock_garmin):
    """Test fetching Garmin data."""
    mock_api = Mock()
    mock_api.get_stats.return_value = {
        "calendarDate": "2025-01-15",
        "steps": 10000
    }

    result = fetch_garmin_data(mock_api, days=1)

    assert len(result) == 1
    assert result[0]["steps"] == 10000
    mock_api.get_stats.assert_called_once()
```

## Pull Request Process

### Before Submitting

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Write clean, well-documented code
   - Follow the code standards above
   - Add tests for new functionality

3. **Test your changes**
   ```bash
   # Run tests (when available)
   pytest

   # Test manually
   python main.py
   ```

4. **Update documentation**
   - Update README.md if you changed user-facing features
   - Update docstrings
   - Add comments for complex logic

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add feature: brief description"
   ```

   Good commit messages:
   - Use present tense ("Add feature" not "Added feature")
   - Be descriptive but concise
   - Reference issue numbers if applicable

   Examples:
   - `Add rate limiting for API calls`
   - `Fix database connection leak in import_json_to_db.py`
   - `Update README with new configuration options`

### Submitting Pull Request

1. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create Pull Request**
   - Go to your fork on GitHub
   - Click "New Pull Request"
   - Select your feature branch
   - Fill out the PR template with:
     - Clear description of changes
     - Motivation and context
     - Related issue numbers
     - Screenshots (if UI changes)
     - Checklist of completed items

3. **PR Review Process**
   - Maintainers will review your PR
   - Address any requested changes
   - Keep the PR focused and manageable
   - Be responsive to feedback

### PR Checklist

- [ ] Code follows project style guidelines
- [ ] Self-review of code completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] Tests added/updated (when applicable)
- [ ] All tests pass
- [ ] No new warnings introduced
- [ ] Security considerations addressed
- [ ] No credentials or sensitive data committed

## Reporting Issues

### Bug Reports

When reporting bugs, include:

- **Description**: Clear description of the bug
- **Steps to Reproduce**: Detailed steps to reproduce the issue
- **Expected Behavior**: What you expected to happen
- **Actual Behavior**: What actually happened
- **Environment**:
  - OS and version
  - Python version
  - MyHealthData version/commit
- **Logs**: Relevant log output or error messages
- **Screenshots**: If applicable

### Feature Requests

When requesting features, include:

- **Problem**: What problem does this solve?
- **Proposed Solution**: How would you like this to work?
- **Alternatives**: Other solutions you've considered
- **Additional Context**: Any other relevant information

### Questions

For questions:

- Check existing issues and documentation first
- Use clear, descriptive titles
- Provide context and what you've tried
- Be patient and respectful

## Development Tips

### Useful Commands

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run main script
python main.py

# Run database import
python import_json_to_db.py

# Check Python version
python --version

# View logs
tail -f logs/app.log
```

### Common Issues

**Import errors**: Make sure virtual environment is activated and dependencies installed

**Authentication failures**: Check your `.settings.py` or `.env` credentials

**Database connection errors**: Verify PostgreSQL is running and credentials are correct

**Rate limiting**: Reduce API_RATE_LIMIT or add delays between requests

## Project Structure

```
MyHealthData/
   main.py                    # Main script for fetching data
   import_json_to_db.py       # Database import script
   mfp_scrape.py             # MyFitnessPal scraper
   dashboard.py              # Dashboard (deprecated)
   garmin_sql_schema.sql     # Database schema
   requirements.txt          # Python dependencies
   README.md                 # User documentation
   CONTRIBUTING.md           # This file
   CODE_IMPROVEMENTS.md      # Improvement recommendations
   .gitignore               # Git ignore rules
   .env.example             # Environment template
   .settings.py             # Settings (not in git)
```

## Getting Help

- **Documentation**: Check README.md and CODE_IMPROVEMENTS.md
- **Issues**: Search existing issues or create a new one
- **Discussions**: Start a discussion for questions
- **Email**: Contact the maintainer (see README for contact info)

## Recognition

Contributors will be recognized in:

- GitHub contributors page
- Release notes for significant contributions
- Special thanks section (for major features)

## License

By contributing, you agree that your contributions will be licensed under the same MIT License that covers this project.

---

Thank you for contributing to MyHealthData!
