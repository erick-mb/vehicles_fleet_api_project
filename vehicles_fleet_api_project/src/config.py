"""Application configuration and environment variables"""

from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    model_config = ConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    # API Configuration
    api_title: str = "Vehicles Fleet API"
    api_version: str = "0.1.0"
    api_description: str = "RESTful service for Mexican truck transportation fleet management"

    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False

    # Database Configuration
    mongodb_url: str = "mongodb://mongodb:27017/vehicles"
    database_name: str = "vehicles"

    # Pagination
    default_page_size: int = 10
    max_page_size: int = 100


settings = Settings()
