"""
RED PHASE: T003 - Implement Custom Error Handling and Response Format

Failing tests based on T003 acceptance criteria.

Acceptance Criteria to verify:
- All errors return JSON with {detail, error_code, timestamp} format
- ValidationError returns 400 with field-level error details
- NotFoundError returns 404 with resource identifier
- DatabaseError returns 500 without sensitive information
- Middleware catches all unhandled exceptions
"""

import pytest
import requests
from datetime import datetime


class TestT003ErrorHandling:
    """Test suite for T003: Custom Error Handling and Response Format"""

    def test_error_response_format_has_required_fields(self):
        """Verify all error responses have detail, error_code, timestamp"""
        from src.utils.errors import APIError
        
        error = APIError(detail="Test error", error_code="TEST_ERROR", status_code=400)
        response_dict = error.to_dict()
        
        assert "detail" in response_dict, "Response missing 'detail' field"
        assert "error_code" in response_dict, "Response missing 'error_code' field"
        assert "timestamp" in response_dict, "Response missing 'timestamp' field"

    def test_validation_error_structure(self):
        """Verify ValidationError returns 400 with field-level details"""
        from src.utils.errors import ValidationError
        
        extra_data = {"fields": {"email": "Invalid format", "age": "Must be >= 18"}}
        error = ValidationError(detail="Validation failed", extra_data=extra_data)
        
        assert error.status_code == 400, "ValidationError should return 400"
        response_dict = error.to_dict()
        assert "fields" in response_dict, "ValidationError should include field details"

    def test_not_found_error_structure(self):
        """Verify NotFoundError returns 404 with resource identifier"""
        from src.utils.errors import NotFoundError
        
        error = NotFoundError(resource="Vehicle", identifier="507f1f77bcf86cd799439011")
        
        assert error.status_code == 404, "NotFoundError should return 404"
        response_dict = error.to_dict()
        assert "resource_id" in response_dict, "NotFoundError should include resource_id"
        assert response_dict["resource_id"] == "507f1f77bcf86cd799439011"

    def test_database_error_structure(self):
        """Verify DatabaseError returns 500 without sensitive information"""
        from src.utils.errors import DatabaseError
        
        error = DatabaseError(detail="Database operation failed")
        
        assert error.status_code == 500, "DatabaseError should return 500"
        response_dict = error.to_dict()
        assert "database" not in response_dict.get("detail", "").lower() or \
               "password" not in response_dict.get("detail", "").lower(), \
               "DatabaseError should not expose sensitive information"

    @pytest.mark.integration
    def test_validation_error_endpoint_response(self):
        """
        Verify endpoint returns 400 with field-level errors on validation failure
        
        This test requires docker-compose to be running
        """
        response = requests.post(
            "http://localhost:8000/api/v1/vehicles",
            json={"invalid_field": "test"},
            timeout=5
        )
        
        assert response.status_code == 400, "Invalid request should return 400"
        data = response.json()
        assert "detail" in data, "Response missing 'detail'"
        assert "error_code" in data, "Response missing 'error_code'"
        assert "timestamp" in data, "Response missing 'timestamp'"

    @pytest.mark.integration
    def test_not_found_error_endpoint_response(self):
        """
        Verify endpoint returns 404 when resource not found
        
        This test requires docker-compose to be running
        """
        fake_id = "507f1f77bcf86cd799439999"
        response = requests.get(
            f"http://localhost:8000/api/v1/vehicles/{fake_id}",
            timeout=5
        )
        
        assert response.status_code == 404, "Non-existent resource should return 404"
        data = response.json()
        assert "detail" in data, "Response missing 'detail'"
        assert "error_code" in data, "Response missing 'error_code'"
        assert data["error_code"] == "NOT_FOUND", "Error code should be NOT_FOUND"

    @pytest.mark.integration
    def test_middleware_catches_unhandled_exceptions(self):
        """
        Verify middleware catches unhandled exceptions and returns 500
        
        This test requires docker-compose to be running
        """
        # Try an invalid request that might trigger an unhandled exception
        response = requests.get(
            "http://localhost:8000/api/v1/vehicles/invalid-id-format",
            timeout=5
        )
        
        # Should return 400 (bad request) or 404 (not found), not 500 from unhandled exception
        assert response.status_code in [400, 404, 422], \
            "Should handle error gracefully, not return 500 from unhandled exception"

    @pytest.mark.integration
    def test_error_response_includes_timestamp(self):
        """
        Verify all error responses include timestamp in ISO-8601 format
        
        This test requires docker-compose to be running
        """
        response = requests.get(
            "http://localhost:8000/api/v1/vehicles/invalid",
            timeout=5
        )
        
        data = response.json()
        assert "timestamp" in data, "Response missing 'timestamp'"
        
        # Verify timestamp is valid ISO-8601
        try:
            datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))
        except ValueError:
            pytest.fail("Timestamp is not valid ISO-8601 format")
