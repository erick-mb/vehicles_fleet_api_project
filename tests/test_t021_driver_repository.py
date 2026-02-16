"""T021: Driver Repository Tests"""

import pytest
from datetime import datetime
from uuid import uuid4

from src.repositories.driver_repository import DriverRepository
from src.models.driver import DriverDocument
from src.models.schemas import DriverStatus
from src.utils.errors import NotFoundError, ValidationError
from src.utils.database import DatabaseConnection


class TestT021DriverRepository:
    """Test suite for driver repository CRUD operations"""

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        repo = DriverRepository()
        # Drop drivers collection before each test
        repo.drivers_collection.delete_many({})
        
        yield
        
        # Clean up after test
        repo.drivers_collection.delete_many({})

    def test_repository_has_drivers_collection(self):
        """Test that repository has access to drivers collection."""
        repo = DriverRepository()
        assert hasattr(repo, 'drivers_collection')
        assert repo.drivers_collection is not None

    def test_create_inserts_document_and_returns_id(self):
        """Test that create() inserts a document and returns the ID."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        driver_doc = {
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "email": "john@example.com",
            "status": DriverStatus.ACTIVE,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        returned_id = repo.create(driver_doc)
        
        assert returned_id is not None
        assert returned_id == driver_id
        
        # Verify document exists in collection
        stored = repo.drivers_collection.find_one({"id": driver_id})
        assert stored is not None
        assert stored["name"] == "John Doe"

    def test_find_by_id_returns_driver(self):
        """Test that find_by_id() returns the correct driver."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        driver_doc = {
            "id": driver_id,
            "name": "Jane Doe",
            "license_number": "DL87654321",
            "phone": "9876543210",
            "license_expiration_date": "2027-06-30",
            "status": DriverStatus.INACTIVE,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        repo.drivers_collection.insert_one(driver_doc)
        
        found = repo.find_by_id(driver_id)
        
        assert found["id"] == driver_id
        assert found["name"] == "Jane Doe"
        assert found["license_number"] == "DL87654321"

    def test_find_by_id_raises_not_found_error(self):
        """Test that find_by_id() raises NotFoundError for missing driver."""
        repo = DriverRepository()
        
        nonexistent_id = uuid4().hex
        
        with pytest.raises(NotFoundError):
            repo.find_by_id(nonexistent_id)

    def test_find_by_id_with_string_id(self):
        """Test that find_by_id() works with string UUID."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        driver_doc = {
            "id": driver_id,
            "name": "Test Driver",
            "license_number": "DL11111111",
            "phone": "1111111111",
            "license_expiration_date": "2025-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        repo.drivers_collection.insert_one(driver_doc)
        
        # Find with string ID
        found = repo.find_by_id(str(driver_id))
        
        assert found["id"] == driver_id

    def test_find_all_returns_paginated_list(self):
        """Test that find_all() returns paginated list of drivers."""
        repo = DriverRepository()
        
        # Insert multiple drivers
        for i in range(5):
            driver_id = uuid4().hex
            repo.drivers_collection.insert_one({
                "id": driver_id,
                "name": f"Driver {i}",
                "license_number": f"DL{i:08d}",
                "phone": f"{i}{i}{i:08d}",
                "license_expiration_date": "2026-12-31",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            })
        
        drivers, total = repo.find_all(limit=10, offset=0)
        
        assert len(drivers) == 5
        assert total == 5

    def test_find_all_respects_limit(self):
        """Test that find_all() respects the limit parameter."""
        repo = DriverRepository()
        
        # Insert 10 drivers
        for i in range(10):
            repo.drivers_collection.insert_one({
                "id": uuid4().hex,
                "name": f"Driver {i}",
                "license_number": f"DL{i:08d}",
                "phone": f"{i}{i}{i:08d}",
                "license_expiration_date": "2026-12-31",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            })
        
        drivers, total = repo.find_all(limit=5, offset=0)
        
        assert len(drivers) == 5
        assert total == 10

    def test_find_all_respects_offset(self):
        """Test that find_all() respects the offset parameter."""
        repo = DriverRepository()
        
        driver_ids = []
        for i in range(10):
            driver_id = uuid4().hex
            driver_ids.append(driver_id)
            repo.drivers_collection.insert_one({
                "id": driver_id,
                "name": f"Driver {i}",
                "license_number": f"DL{i:08d}",
                "phone": f"{i}{i}{i:08d}",
                "license_expiration_date": "2026-12-31",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            })
        
        # Get first page
        page1, total = repo.find_all(limit=3, offset=0)
        assert len(page1) == 3
        assert total == 10
        
        # Get second page
        page2, total = repo.find_all(limit=3, offset=3)
        assert len(page2) == 3
        assert total == 10
        
        # Verify offset works: third page should be different from first
        page3, _ = repo.find_all(limit=3, offset=6)
        assert len(page3) == 3
        # At least page1 and page3 should have different elements
        page1_ids = {d["id"] for d in page1}
        page3_ids = {d["id"] for d in page3}
        # They might overlap slightly, but should not be identical
        assert page1_ids != page3_ids

    def test_update_updates_fields_and_returns_new_document(self):
        """Test that update() modifies fields and returns updated document."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        original_doc = {
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "status": DriverStatus.INACTIVE,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        repo.drivers_collection.insert_one(original_doc)
        
        # Update name and status
        updated = repo.update(driver_id, {
            "name": "Jane Doe",
            "status": DriverStatus.ACTIVE
        })
        
        assert updated["id"] == driver_id
        assert updated["name"] == "Jane Doe"
        assert updated["status"] == DriverStatus.ACTIVE
        assert updated["license_number"] == "DL12345678"  # Unchanged

    def test_update_raises_not_found_for_missing_driver(self):
        """Test that update() raises NotFoundError for missing driver."""
        repo = DriverRepository()
        
        nonexistent_id = uuid4().hex
        
        with pytest.raises(NotFoundError):
            repo.update(nonexistent_id, {"name": "New Name"})

    def test_delete_removes_document(self):
        """Test that delete() removes a driver."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        result = repo.delete(driver_id)
        
        assert result is True
        
        # Verify document is gone
        found = repo.drivers_collection.find_one({"id": driver_id})
        assert found is None

    def test_delete_returns_false_for_missing_driver(self):
        """Test that delete() returns False for nonexistent driver."""
        repo = DriverRepository()
        
        nonexistent_id = uuid4().hex
        result = repo.delete(nonexistent_id)
        
        assert result is False

    def test_uuid_validation_on_find_by_id(self):
        """Test that find_by_id() validates UUID format."""
        repo = DriverRepository()
        
        # Invalid UUID (too short)
        with pytest.raises(ValidationError):
            repo.find_by_id("short")
        
        # Invalid UUID (contains non-hex characters)
        with pytest.raises(ValidationError):
            repo.find_by_id("gggggggggggggggggggggggggggggggg")

    def test_uuid_validation_on_update(self):
        """Test that update() validates UUID format."""
        repo = DriverRepository()
        
        with pytest.raises(ValidationError):
            repo.update("invalid_uuid", {"name": "Test"})

    def test_uuid_validation_on_delete(self):
        """Test that delete() validates UUID format."""
        repo = DriverRepository()
        
        with pytest.raises(ValidationError):
            repo.delete("invalid_uuid")

    def test_find_by_id_case_insensitive(self):
        """Test that find_by_id() handles uppercase UUID."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex  # lowercase
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "Test Driver",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        # Find with uppercase
        found = repo.find_by_id(driver_id.upper())
        
        assert found["id"] == driver_id

    def test_update_case_insensitive(self):
        """Test that update() handles uppercase UUID."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "Original Name",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        # Update with uppercase
        updated = repo.update(driver_id.upper(), {"name": "Updated Name"})
        
        assert updated["name"] == "Updated Name"

    def test_delete_case_insensitive(self):
        """Test that delete() handles uppercase UUID."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "Test Driver",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        # Delete with uppercase
        result = repo.delete(driver_id.upper())
        
        assert result is True
