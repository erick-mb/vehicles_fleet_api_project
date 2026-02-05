"""
RED PHASE: T002 - Configure FastAPI Application and Database Connection

Failing tests based on T002 acceptance criteria.

Acceptance Criteria to verify:
- FastAPI app initializes without errors
- MongoDB connection established on startup
- Connection pool working correctly
- Environment variables loaded from .env file
- Graceful shutdown of MongoDB connection on app shutdown
"""

import pytest
import time
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError


class TestT002ConfigureDatabase:
    """Test suite for T002: Configure FastAPI Application and Database Connection"""

    def test_fastapi_app_initializes_without_errors(self):
        """Verify FastAPI app initializes without errors"""
        try:
            from src.main import app
            assert app is not None, "FastAPI app not initialized"
            assert hasattr(app, "routes"), "FastAPI app missing routes"
        except Exception as e:
            pytest.fail(f"FastAPI app failed to initialize: {e}")

    def test_environment_variables_loaded_from_env_file(self):
        """Verify environment variables are loaded from .env file"""
        from src.config import settings
        
        # Check that settings are loaded
        assert settings.mongodb_url is not None, "MONGODB_URL not loaded"
        assert settings.database_name is not None, "database_name not set"
        assert settings.host is not None, "host not set"
        assert settings.port is not None, "port not set"

    def test_mongodb_url_configuration(self):
        """Verify MongoDB URL is properly configured"""
        from src.config import settings
        
        assert settings.mongodb_url == "mongodb://mongodb:27017/vehicles" or \
               "mongodb://" in settings.mongodb_url, \
               "MONGODB_URL not properly configured"

    @pytest.mark.integration
    def test_mongodb_connection_established_on_startup(self):
        """
        Verify MongoDB connection is established on FastAPI startup
        
        This test requires docker-compose to be running
        """
        from src.utils.database import DatabaseConnection
        
        # Reset connection for this test
        DatabaseConnection.close()
        
        # Test connection
        is_connected = DatabaseConnection.is_connected()
        assert is_connected is True, "MongoDB connection not established"

    @pytest.mark.integration
    def test_connection_pool_working_correctly(self):
        """
        Verify MongoDB connection pool is working
        
        This test requires docker-compose to be running
        """
        from src.utils.database import DatabaseConnection
        
        # Reset connection for this test
        DatabaseConnection.close()
        DatabaseConnection.connect()
        
        # Get collection to test pool
        collection = DatabaseConnection.get_collection("test")
        assert collection is not None, "Failed to get collection from pool"
        
        # Try a ping operation to verify connection is active
        db = DatabaseConnection.get_database()
        result = db.command("ping")
        assert result.get("ok") == 1, "Ping command failed"

    @pytest.mark.integration
    def test_graceful_shutdown_of_mongodb_connection(self):
        """
        Verify MongoDB connection is gracefully closed on shutdown
        
        This test requires docker-compose to be running
        """
        from src.utils.database import DatabaseConnection
        
        # Establish connection
        DatabaseConnection.connect()
        assert DatabaseConnection.is_connected() is True, "Connection not established"
        
        # Close connection - should clear the client
        DatabaseConnection.close()
        # After close, _client should be None
        assert DatabaseConnection._client is None, "Client not properly cleared"
        
        # Reconnect for other tests
        DatabaseConnection.connect()

    @pytest.mark.integration
    def test_fastapi_health_endpoint_uses_database_connection(self):
        """
        Verify health endpoint properly uses database connection manager
        
        This test requires docker-compose to be running
        """
        import requests
        
        response = requests.get("http://localhost:8000/health", timeout=5)
        assert response.status_code in [200, 503], "Health endpoint not responding properly"
        
        data = response.json()
        assert "database_connection" in data, "Health endpoint missing database_connection field"
        assert isinstance(data["database_connection"], bool), "database_connection not boolean"
