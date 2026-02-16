"""T022: Driver Service Tests"""

import pytest
from datetime import datetime, timedelta
from uuid import uuid4

from src.services.driver_service import DriverService
from src.models.schemas import DriverStatus, DriverCreateRequest, DriverUpdateRequest
from src.utils.errors import NotFoundError, ValidationError, ConflictError
from src.utils.database import DatabaseConnection


class TestT022DriverService:
    """Test suite for driver service business logic"""

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        service = DriverService()
        # Drop drivers collection before each test
        service.repository.drivers_collection.delete_many({})
        
        yield
        
        # Clean up after test
        service.repository.drivers_collection.delete_many({})

    def test_create_driver_validates_and_creates(self):
        """Test that create_driver() validates data and creates driver."""
        service = DriverService()
        
        request = DriverCreateRequest(
            name="John Doe",
            license_number="dl12345678",  # lowercase
            phone="1234567890",
            license_expiration_date="2026-12-31",
            email="john@example.com"
        )
        
        driver = service.create_driver(request.model_dump(exclude_unset=True))
        
        assert driver["id"] is not None
        assert driver["name"] == "John Doe"
        assert driver["license_number"] == "DL12345678"  # auto-uppercase
        assert driver["phone"] == "1234567890"
        assert driver["status"] == "inactive"  # default status
        assert driver["email"] == "john@example.com"
        assert driver["created_at"] is not None
        assert driver["updated_at"] is not None

    def test_create_driver_auto_uppercases_license_number(self):
        """Test that create_driver() auto-converts license_number to uppercase."""
        service = DriverService()
        
        request = DriverCreateRequest(
            name="Jane Doe",
            license_number="dl87654321",
            phone="9876543210",
            license_expiration_date="2027-06-30"
        )
        
        driver = service.create_driver(request.model_dump(exclude_unset=True))
        
        assert driver["license_number"] == "DL87654321"

    def test_create_driver_status_default_to_inactive(self):
        """Test that create_driver() sets default status to inactive."""
        service = DriverService()
        
        request = DriverCreateRequest(
            name="Test Driver",
            license_number="DL11111111",
            phone="1111111111",
            license_expiration_date="2025-12-31"
        )
        
        driver = service.create_driver(request.model_dump(exclude_unset=True))
        
        assert driver["status"] == "inactive"

    def test_create_driver_detects_duplicate_license_number(self):
        """Test that create_driver() detects duplicate license numbers."""
        service = DriverService()
        
        request1 = DriverCreateRequest(
            name="Driver One",
            license_number="DL12345678",
            phone="1111111111",
            license_expiration_date="2026-12-31"
        )
        
        # Create first driver
        service.create_driver(request1.model_dump(exclude_unset=True))
        
        # Try to create driver with same license number
        request2 = DriverCreateRequest(
            name="Driver Two",
            license_number="DL12345678",  # same license
            phone="2222222222",
            license_expiration_date="2026-12-31"
        )
        
        with pytest.raises(ConflictError):
            service.create_driver(request2.model_dump(exclude_unset=True))

    def test_create_driver_detects_duplicate_phone(self):
        """Test that create_driver() detects duplicate phone numbers."""
        service = DriverService()
        
        request1 = DriverCreateRequest(
            name="Driver One",
            license_number="DL11111111",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        
        service.create_driver(request1.model_dump(exclude_unset=True))
        
        request2 = DriverCreateRequest(
            name="Driver Two",
            license_number="DL22222222",
            phone="1234567890",  # same phone
            license_expiration_date="2026-12-31"
        )
        
        with pytest.raises(ConflictError):
            service.create_driver(request2.model_dump(exclude_unset=True))

    def test_create_driver_detects_duplicate_email(self):
        """Test that create_driver() detects duplicate emails."""
        service = DriverService()
        
        request1 = DriverCreateRequest(
            name="Driver One",
            license_number="DL11111111",
            phone="1111111111",
            license_expiration_date="2026-12-31",
            email="driver@example.com"
        )
        
        service.create_driver(request1.model_dump(exclude_unset=True))
        
        request2 = DriverCreateRequest(
            name="Driver Two",
            license_number="DL22222222",
            phone="2222222222",
            license_expiration_date="2026-12-31",
            email="driver@example.com"  # same email
        )
        
        with pytest.raises(ConflictError):
            service.create_driver(request2.model_dump(exclude_unset=True))

    def test_get_driver_retrieves_single_driver(self):
        """Test that get_driver() retrieves a single driver."""
        service = DriverService()
        
        request = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        
        created = service.create_driver(request.model_dump(exclude_unset=True))
        retrieved = service.get_driver(created["id"])
        
        assert retrieved["id"] == created["id"]
        assert retrieved["name"] == "John Doe"

    def test_get_driver_raises_not_found(self):
        """Test that get_driver() raises NotFoundError for missing driver."""
        service = DriverService()
        
        nonexistent_id = uuid4().hex
        
        with pytest.raises(NotFoundError):
            service.get_driver(nonexistent_id)

    def test_list_drivers_returns_paginated_list(self):
        """Test that list_drivers() returns paginated list."""
        service = DriverService()
        
        # Create multiple drivers
        for i in range(5):
            request = DriverCreateRequest(
                name=f"Driver {i}",
                license_number=f"DL{i:08d}",
                phone=f"{i}{i}{i:08d}",
                license_expiration_date="2026-12-31"
            )
            service.create_driver(request.model_dump(exclude_unset=True))
        
        drivers, total = service.list_drivers(limit=10, offset=0)
        
        assert len(drivers) == 5
        assert total == 5
        assert drivers[0]["id"] is not None

    def test_list_drivers_respects_limit(self):
        """Test that list_drivers() respects pagination limit."""
        service = DriverService()
        
        for i in range(10):
            request = DriverCreateRequest(
                name=f"Driver {i}",
                license_number=f"DL{i:08d}",
                phone=f"{i}{i}{i:08d}",
                license_expiration_date="2026-12-31"
            )
            service.create_driver(request.model_dump(exclude_unset=True))
        
        drivers, total = service.list_drivers(limit=5, offset=0)
        
        assert len(drivers) == 5
        assert total == 10

    def test_update_driver_validates_and_updates(self):
        """Test that update_driver() validates and updates driver."""
        service = DriverService()
        
        # Create driver
        request = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        
        created = service.create_driver(request.model_dump(exclude_unset=True))
        
        # Update driver
        update_request = DriverUpdateRequest(
            status="active",
            phone="9876543210"
        )
        
        updated = service.update_driver(created["id"], update_request.model_dump(exclude_unset=True))
        
        assert updated["status"] == "active"
        assert updated["phone"] == "9876543210"
        assert updated["name"] == "John Doe"  # unchanged
        assert updated["license_number"] == "DL12345678"  # unchanged

    def test_update_driver_raises_not_found(self):
        """Test that update_driver() raises NotFoundError for missing driver."""
        service = DriverService()
        
        nonexistent_id = uuid4().hex
        update_request = DriverUpdateRequest(name="New Name")
        
        with pytest.raises(NotFoundError):
            service.update_driver(nonexistent_id, update_request.model_dump(exclude_unset=True))

    def test_update_driver_detects_duplicate_license(self):
        """Test that update_driver() detects duplicate license numbers."""
        service = DriverService()
        
        # Create two drivers
        request1 = DriverCreateRequest(
            name="Driver One",
            license_number="DL11111111",
            phone="1111111111",
            license_expiration_date="2026-12-31"
        )
        driver1 = service.create_driver(request1.model_dump(exclude_unset=True))
        
        request2 = DriverCreateRequest(
            name="Driver Two",
            license_number="DL22222222",
            phone="2222222222",
            license_expiration_date="2026-12-31"
        )
        driver2 = service.create_driver(request2.model_dump(exclude_unset=True))
        
        # Try to change driver1's license to driver2's license
        update_request = DriverUpdateRequest(license_number="DL22222222")
        
        with pytest.raises(ConflictError):
            service.update_driver(driver1["id"], update_request.model_dump(exclude_unset=True))

    def test_delete_driver_removes_driver(self):
        """Test that delete_driver() removes a driver."""
        service = DriverService()
        
        request = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        
        created = service.create_driver(request.model_dump(exclude_unset=True))
        result = service.delete_driver(created["id"])
        
        assert result is True
        
        # Verify driver is gone
        with pytest.raises(NotFoundError):
            service.get_driver(created["id"])

    def test_delete_driver_returns_false_for_missing_driver(self):
        """Test that delete_driver() returns False for missing driver."""
        service = DriverService()
        
        nonexistent_id = uuid4().hex
        result = service.delete_driver(nonexistent_id)
        
        assert result is False

    def test_service_handles_timestamps_correctly(self):
        """Test that service handles created_at and updated_at correctly."""
        service = DriverService()
        
        request = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        
        created = service.create_driver(request.model_dump(exclude_unset=True))
        created_at = created["created_at"]
        
        # Small delay
        import time
        time.sleep(0.1)
        
        # Update driver
        update_request = DriverUpdateRequest(name="Jane Doe")
        updated = service.update_driver(created["id"], update_request.model_dump(exclude_unset=True))
        
        # created_at should be unchanged
        assert updated["created_at"] == created_at
        # updated_at should be later
        assert updated["updated_at"] >= created_at

    def test_response_timestamps_are_iso8601_strings(self):
        """Test that timestamps in responses are ISO8601 strings with Z suffix."""
        service = DriverService()
        
        request = DriverCreateRequest(
            name="John Doe",
            license_number="DL12345678",
            phone="1234567890",
            license_expiration_date="2026-12-31"
        )
        
        driver = service.create_driver(request.model_dump(exclude_unset=True))
        
        # Check that timestamps are strings (already converted to ISO8601 with Z)
        assert isinstance(driver["created_at"], str)
        assert isinstance(driver["updated_at"], str)
        assert driver["created_at"].endswith("Z")
        assert driver["updated_at"].endswith("Z")
