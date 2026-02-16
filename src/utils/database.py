"""MongoDB database connection management"""

from typing import Optional
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from src.config import settings


class DatabaseConnection:
    """Manager for MongoDB connection lifecycle"""

    _client: Optional[MongoClient] = None
    _db = None

    @classmethod
    def _get_connection_url(cls) -> str:
        """
        Get MongoDB connection URL from settings or environment.
        Tries localhost first for local development/testing.
        
        Returns:
            str: MongoDB connection URL
        """
        import os
        # Check for test database URL in environment first
        test_url = os.getenv("MONGODB_TEST_URL")
        if test_url:
            return test_url
        # Check if running tests with localhost override
        mongodb_url = os.getenv("MONGODB_URL")
        if mongodb_url:
            return mongodb_url
        # Fall back to settings
        return settings.mongodb_url

    @classmethod
    def connect(cls) -> MongoClient:
        """
        Establish MongoDB connection.

        Returns:
            MongoClient: Connected MongoDB client

        Raises:
            ConnectionFailure: If connection fails
        """
        if cls._client is None:
            connection_url = cls._get_connection_url()
            cls._client = MongoClient(
                connection_url,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000,
            )
            # Test connection
            try:
                cls._client.admin.command("ping")
            except ServerSelectionTimeoutError as e:
                cls._client = None
                raise ConnectionFailure(f"Cannot connect to MongoDB at {connection_url}") from e

        return cls._client

    @classmethod
    def get_database(cls):
        """
        Get database instance.

        Returns:
            Database: MongoDB database instance
        """
        if cls._client is None:
            cls.connect()
        return cls._client[settings.database_name]

    @classmethod
    def get_collection(cls, collection_name: str):
        """
        Get collection instance.

        Args:
            collection_name: Name of collection

        Returns:
            Collection: MongoDB collection instance
        """
        db = cls.get_database()
        return db[collection_name]

    @classmethod
    def close(cls):
        """Close database connection"""
        if cls._client is not None:
            cls._client.close()
            cls._client = None
            cls._db = None

    @classmethod
    def is_connected(cls) -> bool:
        """
        Check if database is connected.
        Attempts connection if not already connected.

        Returns:
            bool: True if connected, False otherwise
        """
        if cls._client is None:
            try:
                cls.connect()
            except Exception:
                return False

        try:
            cls._client.admin.command("ping")
            return True
        except Exception:
            return False
