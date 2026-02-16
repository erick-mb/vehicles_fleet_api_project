"""Pytest configuration and shared fixtures"""

import pytest
import os
from pathlib import Path
from pymongo import MongoClient
from uuid import uuid4

# SET TEST DATABASE URL BEFORE ANY IMPORTS
os.environ["MONGODB_TEST_URL"] = os.getenv("MONGODB_TEST_URL", "mongodb://localhost:27017/vehicles_test")
os.environ["MONGODB_URL"] = os.environ["MONGODB_TEST_URL"]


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


@pytest.fixture(scope="function", autouse=True)
def cleanup_test_mongodb():
    """Clean up MongoDB collections before each test module"""
    mongo_url = os.getenv("MONGODB_TEST_URL", "mongodb://localhost:27017/vehicles_test")
    client = MongoClient(mongo_url)
    db = client.get_database()
    
    # Drop old collections and their indexes
    for collection_name in ["vehicles", "drivers", "assignments"]:
        try:
            db.drop_collection(collection_name)
        except Exception:
            pass
    
    client.close()
    
    yield


@pytest.fixture
def valid_uuid():
    """Generate a valid UUID (32 hex chars)"""
    return uuid4().hex


@pytest.fixture
def invalid_uuid():
    """Generate an invalid UUID (too short)"""
    return "698cee26330e66774d94a4a4"  # 24 chars instead of 32
