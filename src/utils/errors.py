"""Custom error classes for consistent error handling"""

from datetime import datetime
from typing import Optional, Dict, Any


class APIError(Exception):
    """Base API error class"""

    def __init__(
        self,
        detail: str,
        error_code: str,
        status_code: int = 500,
        extra_data: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize APIError.

        Args:
            detail: Human-readable error message
            error_code: Machine-readable error code
            status_code: HTTP status code
            extra_data: Additional error context
        """
        self.detail = detail
        self.error_code = error_code
        self.status_code = status_code
        self.extra_data = extra_data or {}
        super().__init__(self.detail)

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert error to dictionary for JSON response.

        Returns:
            dict: Error response dictionary
        """
        return {
            "detail": self.detail,
            "error_code": self.error_code,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            **self.extra_data,
        }


class ValidationError(APIError):
    """Validation error - 400 Bad Request"""

    def __init__(self, detail: str, extra_data: Optional[Dict[str, Any]] = None):
        """Initialize ValidationError"""
        super().__init__(
            detail=detail,
            error_code="VALIDATION_ERROR",
            status_code=400,
            extra_data=extra_data,
        )


class NotFoundError(APIError):
    """Resource not found - 404 Not Found"""

    def __init__(
        self,
        detail: str = None,
        resource: str = None,
        identifier: Optional[str] = None,
        resource_id: Optional[str] = None,
    ):
        """
        Initialize NotFoundError.

        Args:
            detail: Human-readable error message (alternative to resource)
            resource: Type of resource not found (e.g., "Vehicle")
            identifier: Resource identifier (alternative to resource_id)
            resource_id: Resource ID to include in response
        """
        # Support both (detail + resource_id) and (resource + identifier) patterns
        if detail:
            error_detail = detail
            extra_data = {}
            if resource_id:
                extra_data["resource_id"] = resource_id
        else:
            error_detail = f"{resource} not found"
            extra_data = {}
            resource_id = identifier or resource_id
            if resource_id:
                error_detail += f": {resource_id}"
                extra_data["resource_id"] = resource_id

        super().__init__(
            detail=error_detail,
            error_code="NOT_FOUND",
            status_code=404,
            extra_data=extra_data,
        )


class DatabaseError(APIError):
    """Database operation error - 500 Internal Server Error"""

    def __init__(self, detail: str = "Database operation failed"):
        """Initialize DatabaseError without exposing sensitive info"""
        super().__init__(
            detail=detail,
            error_code="DATABASE_ERROR",
            status_code=500,
        )


class ConflictError(APIError):
    """Conflict error - 409 Conflict"""

    def __init__(self, detail: str, extra_data: Optional[Dict[str, Any]] = None):
        """Initialize ConflictError"""
        super().__init__(
            detail=detail,
            error_code="CONFLICT",
            status_code=409,
            extra_data=extra_data,
        )


class ServiceUnavailableError(APIError):
    """Service unavailable - 503 Service Unavailable"""

    def __init__(self, detail: str = "Service temporarily unavailable"):
        """Initialize ServiceUnavailableError"""
        super().__init__(
            detail=detail,
            error_code="SERVICE_UNAVAILABLE",
            status_code=503,
        )
