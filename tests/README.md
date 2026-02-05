# Vehicles Fleet API Tests

Pytest test suite for Spec Driven Development (SDD) methodology.

## Running Tests

```bash
# All tests
pytest

# Only unit tests (no integration/docker required)
pytest -m "not integration"

# Only integration tests (requires docker-compose up)
pytest -m "integration"

# With coverage report
pytest --cov=src --cov-report=term-missing
```

## Test Structure

- `test_t001_initialization.py` - T001 project initialization tests
