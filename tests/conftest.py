"""Pytest configuration and shared fixtures"""

import pytest
import os
from pathlib import Path


@pytest.fixture(scope="session")
def project_root():
    """Return the project root directory"""
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def test_db_url():
    """Return MongoDB test database URL"""
    return os.getenv("MONGODB_TEST_URL", "mongodb://localhost:27017/vehicles_test")


@pytest.fixture(scope="session", autouse=True)
def setup_test_mongodb_url():
    """Override MongoDB URL for local testing before importing app"""
    # Set environment variable before any imports
    os.environ["MONGODB_URL"] = os.getenv("MONGODB_TEST_URL", "mongodb://localhost:27017/vehicles_test")
    
    # Reload settings module to pick up the new environment variable
    import importlib
    import src.config
    importlib.reload(src.config)
