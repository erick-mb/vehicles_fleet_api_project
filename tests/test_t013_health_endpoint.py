"""
T013: GET /health endpoint tests
Tests the health check endpoint that reports API and database connectivity status.
"""

import pytest
import os
import time
from datetime import datetime

# Set test environment BEFORE any imports
os.environ["MONGODB_URL"] = os.getenv("MONGODB_TEST_URL", "mongodb://localhost:27017/vehicles_test")

# Reload config module to pick up test environment
import importlib
import sys
if 'src.config' in sys.modules:
    importlib.reload(sys.modules['src.config'])
if 'src.main' in sys.modules:
    importlib.reload(sys.modules['src.main'])

from fastapi.testclient import TestClient
from bson import ObjectId

from src.main import app
from src.utils.database import DatabaseConnection


# Fixtures
@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)


class TestHealthEndpoint:
    """Test suite for GET /health endpoint"""
    
    def test_health_endpoint_exists(self, client):
        """Test that health endpoint exists."""
        response = client.get("/health")
        assert response.status_code in [200, 503]  # Not 404 or 405
    
    def test_health_returns_200_when_healthy(self, client):
        """Test that health returns 200 OK when all services operational."""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        response = client.get("/health")
        assert response.status_code == 200
    
    def test_health_response_has_status_field(self, client):
        """Test that response includes status field."""
        response = client.get("/health")
        data = response.json()
        assert "status" in data
    
    def test_health_response_has_database_connection_field(self, client):
        """Test that response includes database_connection field."""
        response = client.get("/health")
        data = response.json()
        assert "database_connection" in data
    
    def test_health_status_is_healthy_when_db_connected(self, client):
        """Test that status is 'healthy' when database is reachable."""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database_connection"] is True
    
    def test_health_response_includes_timestamp(self, client):
        """Test that response includes ISO-8601 timestamp."""
        response = client.get("/health")
        data = response.json()
        assert "timestamp" in data
        
        # Verify timestamp is ISO-8601 format
        timestamp_str = data["timestamp"]
        try:
            datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            pytest.fail(f"Timestamp '{timestamp_str}' is not valid ISO-8601 format")
    
    def test_health_response_includes_version(self, client):
        """Test that response includes version field."""
        response = client.get("/health")
        data = response.json()
        assert "version" in data
        assert isinstance(data["version"], str)
    
    def test_health_response_time_under_100ms(self, client):
        """Test that response time is under 100ms."""
        start_time = time.time()
        response = client.get("/health")
        elapsed_time = (time.time() - start_time) * 1000  # Convert to milliseconds
        
        assert elapsed_time < 100, f"Response took {elapsed_time}ms, expected < 100ms"
    
    def test_health_response_json_format(self, client):
        """Test that response is valid JSON."""
        response = client.get("/health")
        assert response.headers.get("content-type", "").startswith("application/json")
        data = response.json()
        assert isinstance(data, dict)
    
    def test_health_database_connection_boolean(self, client):
        """Test that database_connection is boolean."""
        response = client.get("/health")
        data = response.json()
        assert isinstance(data["database_connection"], bool)
    
    def test_health_status_string_values(self, client):
        """Test that status is either 'healthy' or 'unhealthy'."""
        response = client.get("/health")
        data = response.json()
        assert data["status"] in ["healthy", "unhealthy"]
    
    def test_health_response_consistency(self, client):
        """Test that multiple calls return consistent results."""
        response1 = client.get("/health")
        data1 = response1.json()
        
        response2 = client.get("/health")
        data2 = response2.json()
        
        # Status and database connection should be the same
        assert data1["status"] == data2["status"]
        assert data1["database_connection"] == data2["database_connection"]
    
    def test_health_version_format(self, client):
        """Test that version follows semantic versioning."""
        response = client.get("/health")
        data = response.json()
        version = data["version"]
        
        # Should be in format like "1.0.0" or "0.1.0"
        parts = version.split(".")
        assert len(parts) >= 2, f"Version '{version}' should follow semantic versioning"
        
        # Each part should be numeric
        for part in parts[:3]:  # At least major.minor.patch
            assert part.isdigit(), f"Version part '{part}' should be numeric"
