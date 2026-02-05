"""Health check route - API and database connectivity status"""

from datetime import datetime
from fastapi import APIRouter
import threading

from src.config import settings
from src.utils.database import DatabaseConnection

router = APIRouter(tags=["Health"])

# Cache for database connection status with timeout
_db_check_cache = {"status": False, "timestamp": None}
_cache_timeout = 5  # seconds


@router.get("/health")
def health_check():
    """
    Health check endpoint.

    Returns service status and database connectivity.

    Returns:
        dict: Health status with database connection info

    Response Codes:
        200: All services healthy (database connected)
        503: Database unreachable
    """
    # Check if cache is still valid
    now = datetime.utcnow().timestamp()
    if _db_check_cache["timestamp"] is None or (now - _db_check_cache["timestamp"]) > _cache_timeout:
        # Update cache with timeout to prevent blocking
        def check_db():
            try:
                _db_check_cache["status"] = DatabaseConnection.is_connected()
            except Exception:
                _db_check_cache["status"] = False
            _db_check_cache["timestamp"] = now
        
        thread = threading.Thread(target=check_db, daemon=True)
        thread.start()
        thread.join(timeout=1.0)  # Wait max 1 second for DB check

    is_db_connected = _db_check_cache["status"]
    timestamp = datetime.utcnow().isoformat() + "Z"

    if not is_db_connected:
        # Return 503 but with proper health response structure
        from fastapi import status as http_status
        from fastapi.responses import JSONResponse
        
        return JSONResponse(
            status_code=http_status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "database_connection": False,
                "timestamp": timestamp,
                "version": settings.api_version,
            }
        )

    return {
        "status": "healthy",
        "database_connection": is_db_connected,
        "timestamp": timestamp,
        "version": settings.api_version,
    }
