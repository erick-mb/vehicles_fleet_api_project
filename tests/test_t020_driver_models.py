"""T020: Driver Data Models and Schemas Tests"""

import pytest
from datetime import datetime, timedelta
from pydantic import ValidationError

from src.models.driver import DriverDocument
from src.models.schemas import (
    DriverStatus,
    DriverCreateRequest,
    DriverResponse,
    DriverUpdateRequest,
)


class TestT020DriverModels:
    """Test suite for Driver models and schemas"""

    def test_driver_status_enum_defined(self):
        """Test that DriverStatus enum is defined with correct values."""
        assert hasattr(DriverStatus, "ACTIVE")
        assert hasattr(DriverStatus, "INACTIVE")
        assert hasattr(DriverStatus, "SUSPENDED")
        assert DriverStatus.ACTIVE.value == "active"
        assert DriverStatus.INACTIVE.value == "inactive"
        assert DriverStatus.SUSPENDED.value == "suspended"

    def test_driver_create_request_has_required_fields(self):
        """Test that DriverCreateRequest requires all necessary fields."""
        with pytest.raises(ValidationError) as exc_info:
            DriverCreateRequest()
        
        errors = exc_info.value.errors()
        field_names = {error['loc'][0] for error in errors}
        
        assert 'name' in field_names
        assert 'license_number' in field_names
        assert 'phone' in field_names
        assert 'license_expiration_date' in field_names

    def test_driver_create_request_validates_license_number_format(self):
        """Test that license_number validation works."""
        # Valid license number (8-13 alphanumeric)
        valid_request = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        assert valid_request.license_number == "DL12345678"

        # Invalid: too short
        with pytest.raises(ValidationError):
            DriverCreateRequest(
                name="John Doe",
                license_number="DL123",  # < 8 chars
                phone="1234567890",
                license_expiration_date="2026-12-31"
            )

        # Invalid: too long
        with pytest.raises(ValidationError):
            DriverCreateRequest(
                name="John Doe",
                license_number="DL12345678901234",  # > 13 chars
                phone="1234567890",
                license_expiration_date="2026-12-31"
            )

    def test_driver_create_request_validates_phone_format(self):
        """Test that phone number must be exactly 10 digits."""
        # Valid phone
        valid_request = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        assert valid_request.phone == "1234567890"

        # Invalid: wrong length
        with pytest.raises(ValidationError):
            DriverCreateRequest(
                name="John Doe",
                license_number="DL12345678",
                phone="123456789",  # 9 digits
                license_expiration_date="2026-12-31"
            )

    def test_driver_create_request_email_optional(self):
        """Test that email is optional in create request."""
        request_without_email = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        assert request_without_email.email is None

        request_with_email = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31",
            email="john@example.com"
        )
        assert request_with_email.email == "john@example.com"

    def test_driver_response_includes_id_and_timestamps(self):
        """Test that DriverResponse includes all required fields."""
        from uuid import uuid4
        from datetime import datetime
        
        driver_id = uuid4().hex
        now = datetime.utcnow().isoformat() + "Z"  # ISO8601 string with Z
        
        response = DriverResponse(
            id=driver_id,
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31",
            status=DriverStatus.ACTIVE,
            created_at=now,
            updated_at=now
        )
        
        assert response.id == driver_id
        assert response.name == "John Doe"
        assert response.status == DriverStatus.ACTIVE
        assert response.created_at is not None
        assert response.updated_at is not None

    def test_driver_update_request_allows_partial_updates(self):
        """Test that DriverUpdateRequest makes all fields optional."""
        # Can update just one field
        partial_update = DriverUpdateRequest(status=DriverStatus.ACTIVE)
        assert partial_update.status == DriverStatus.ACTIVE

        # Can update multiple fields
        multi_update = DriverUpdateRequest(
            phone="9876543210",
            status=DriverStatus.SUSPENDED
        )
        assert multi_update.phone == "9876543210"
        assert multi_update.status == DriverStatus.SUSPENDED

    def test_driver_document_has_all_required_fields(self):
        """Test that DriverDocument includes all database fields."""
        from uuid import uuid4
        
        driver_id = uuid4().hex
        now = datetime.utcnow()
        
        doc = DriverDocument(
            id=driver_id,
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31",
            email="john@example.com",
            status=DriverStatus.ACTIVE,
            created_at=now,
            updated_at=now
        )
        
        assert doc.id == driver_id
        assert doc.name == "John Doe"
        assert doc.license_number == "DL12345678"
        assert doc.phone == "1234567890"
        assert doc.license_expiration_date == "2026-12-31"
        assert doc.email == "john@example.com"
        assert doc.status == DriverStatus.ACTIVE
        assert doc.created_at == now
        assert doc.updated_at == now

    def test_driver_document_status_default_to_inactive(self):
        """Test that driver status defaults to inactive."""
        from uuid import uuid4
        
        doc = DriverDocument(
            id=uuid4().hex,
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        
        assert doc.status == DriverStatus.INACTIVE

    def test_driver_response_json_schema(self):
        """Test that DriverResponse generates valid JSON schema."""
        schema = DriverResponse.model_json_schema()
        
        assert 'properties' in schema
        assert 'id' in schema['properties']
        assert 'name' in schema['properties']
        assert 'license_number' in schema['properties']
        assert 'phone' in schema['properties']
        assert 'status' in schema['properties']
        assert 'created_at' in schema['properties']
        assert 'updated_at' in schema['properties']

    def test_driver_create_request_json_serializable(self):
        """Test that DriverCreateRequest can be serialized to JSON."""
        request = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31",
            email="john@example.com"
        )
        
        json_data = request.model_dump_json()
        assert json_data is not None
        assert '"name"' in json_data
        assert '"John Doe"' in json_data
        assert '"license_number"' in json_data
        assert '"DL12345678"' in json_data

    def test_all_driver_schemas_have_type_hints(self):
        """Test that all driver schemas have proper type hints."""
        assert hasattr(DriverCreateRequest, '__annotations__')
        assert hasattr(DriverResponse, '__annotations__')
        assert hasattr(DriverUpdateRequest, '__annotations__')
        
        # Verify key fields are annotated
        assert len(DriverCreateRequest.__annotations__) > 0
        assert len(DriverResponse.__annotations__) > 0

    def test_driver_update_request_validates_enum_values(self):
        """Test that invalid status values are rejected."""
        with pytest.raises(ValidationError):
            DriverUpdateRequest(status="invalid_status")
        
        # Valid statuses should work
        for status in [DriverStatus.ACTIVE, DriverStatus.INACTIVE, DriverStatus.SUSPENDED]:
            update = DriverUpdateRequest(status=status)
            assert update.status == status
