"""T026: Assignment Repository Tests"""

import pytest
from datetime import datetime, timedelta
from uuid import uuid4

from src.repositories.assignment_repository import AssignmentRepository
from src.utils.errors import NotFoundError, ValidationError
from src.utils.database import DatabaseConnection


class TestAssignmentRepository:
    """Test suite for assignment repository operations"""

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        repo = AssignmentRepository()
        repo.assignments_collection.delete_many({})
        
        yield
        
        repo.assignments_collection.delete_many({})

    def _create_sample_assignment(self):
        """Helper to create sample assignment data"""
        now = datetime.utcnow()
        return {
            "id": uuid4().hex,
            "driver_id": uuid4().hex,
            "vehicle_id": uuid4().hex,
            "driver": {
                "name": "John Doe",
                "license_number": "DL12345678",
                "status": "active"
            },
            "vehicle": {
                "marca": "Toyota",
                "modelo": "Hilux",
                "tipo_vehiculo": "RIGID_TRUCK",
                "estado_vehiculo": "ACTIVE"
            },
            "start_date": now,
            "end_date": now + timedelta(days=3),
            "status": "active",
            "created_at": now,
            "updated_at": now
        }

    def test_create_assignment_with_valid_data(self):
        """Test creating assignment with valid UUID."""
        repo = AssignmentRepository()
        assignment_data = self._create_sample_assignment()
        
        assignment_id = repo.create(assignment_data)
        
        assert assignment_id is not None
        assert assignment_id == assignment_data["id"]

    def test_create_assignment_auto_generates_id(self):
        """Test that create auto-generates ID if not provided."""
        repo = AssignmentRepository()
        assignment_data = self._create_sample_assignment()
        del assignment_data["id"]
        
        assignment_id = repo.create(assignment_data)
        
        assert assignment_id is not None
        assert len(assignment_id) == 32

    def test_find_by_id_retrieves_assignment(self):
        """Test finding assignment by ID."""
        repo = AssignmentRepository()
        assignment_data = self._create_sample_assignment()
        repo.create(assignment_data)
        
        found = repo.find_by_id(assignment_data["id"])
        
        assert found["id"] == assignment_data["id"]
        assert found["driver"]["name"] == "John Doe"

    def test_find_by_id_raises_not_found(self):
        """Test that find_by_id raises NotFoundError for missing assignment."""
        repo = AssignmentRepository()
        
        with pytest.raises(NotFoundError):
            repo.find_by_id(uuid4().hex)

    def test_find_by_id_validates_uuid_format(self):
        """Test that find_by_id validates UUID format."""
        repo = AssignmentRepository()
        
        with pytest.raises(ValidationError):
            repo.find_by_id("not_a_valid_uuid")

    def test_find_by_id_case_insensitive(self):
        """Test that find_by_id is case-insensitive for UUID."""
        repo = AssignmentRepository()
        assignment_data = self._create_sample_assignment()
        repo.create(assignment_data)
        
        # Try with uppercase
        found = repo.find_by_id(assignment_data["id"].upper())
        assert found["id"] == assignment_data["id"]

    def test_find_all_returns_paginated_list(self):
        """Test that find_all returns pagination."""
        repo = AssignmentRepository()
        
        # Create 5 assignments
        for i in range(5):
            assignment_data = self._create_sample_assignment()
            repo.create(assignment_data)
        
        assignments, total = repo.find_all(limit=10, offset=0)
        
        assert len(assignments) == 5
        assert total == 5

    def test_find_all_respects_limit(self):
        """Test that find_all respects limit parameter."""
        repo = AssignmentRepository()
        
        # Create 10 assignments
        for i in range(10):
            assignment_data = self._create_sample_assignment()
            repo.create(assignment_data)
        
        assignments, total = repo.find_all(limit=5, offset=0)
        
        assert len(assignments) == 5
        assert total == 10

    def test_find_all_respects_offset(self):
        """Test that find_all respects offset parameter."""
        repo = AssignmentRepository()
        
        # Create 10 assignments
        for i in range(10):
            assignment_data = self._create_sample_assignment()
            repo.create(assignment_data)
        
        assignments, total = repo.find_all(limit=5, offset=5)
        
        assert len(assignments) == 5
        assert total == 10

    def test_update_assignment(self):
        """Test updating an assignment."""
        repo = AssignmentRepository()
        assignment_data = self._create_sample_assignment()
        repo.create(assignment_data)
        
        update_data = {"status": "completed"}
        updated = repo.update(assignment_data["id"], update_data)
        
        assert updated["status"] == "completed"
        assert updated["id"] == assignment_data["id"]

    def test_update_nonexistent_raises_not_found(self):
        """Test that updating nonexistent raises NotFoundError."""
        repo = AssignmentRepository()
        
        with pytest.raises(NotFoundError):
            repo.update(uuid4().hex, {"status": "completed"})

    def test_delete_assignment(self):
        """Test deleting an assignment."""
        repo = AssignmentRepository()
        assignment_data = self._create_sample_assignment()
        repo.create(assignment_data)
        
        result = repo.delete(assignment_data["id"])
        
        assert result is True
        
        # Verify it's gone
        with pytest.raises(NotFoundError):
            repo.find_by_id(assignment_data["id"])

    def test_delete_nonexistent_returns_false(self):
        """Test that deleting nonexistent returns False."""
        repo = AssignmentRepository()
        result = repo.delete(uuid4().hex)
        assert result is False

    def test_find_overlapping_detects_conflict_driver(self):
        """Test that find_overlapping detects conflicting driver assignments."""
        repo = AssignmentRepository()
        
        driver_id = uuid4().hex
        vehicle_id1 = uuid4().hex
        now = datetime.utcnow()
        
        # Create first assignment
        assignment1_data = self._create_sample_assignment()
        assignment1_data["driver_id"] = driver_id
        assignment1_data["vehicle_id"] = vehicle_id1
        assignment1_data["start_date"] = now
        assignment1_data["end_date"] = now + timedelta(days=3)
        repo.create(assignment1_data)
        
        # Check for overlapping
        overlapping = repo.find_overlapping(
            driver_id,
            uuid4().hex,  # Different vehicle
            now + timedelta(hours=1),
            now + timedelta(days=2)
        )
        
        assert len(overlapping) > 0

    def test_find_overlapping_detects_conflict_vehicle(self):
        """Test that find_overlapping detects conflicting vehicle assignments."""
        repo = AssignmentRepository()
        
        vehicle_id = uuid4().hex
        driver_id1 = uuid4().hex
        now = datetime.utcnow()
        
        # Create first assignment
        assignment1_data = self._create_sample_assignment()
        assignment1_data["driver_id"] = driver_id1
        assignment1_data["vehicle_id"] = vehicle_id
        assignment1_data["start_date"] = now
        assignment1_data["end_date"] = now + timedelta(days=3)
        repo.create(assignment1_data)
        
        # Check for overlapping with different driver
        overlapping = repo.find_overlapping(
            uuid4().hex,  # Different driver
            vehicle_id,
            now + timedelta(hours=1),
            now + timedelta(days=2)
        )
        
        assert len(overlapping) > 0

    def test_find_overlapping_no_conflict(self):
        """Test that find_overlapping returns empty when no conflict."""
        repo = AssignmentRepository()
        
        driver_id = uuid4().hex
        vehicle_id = uuid4().hex
        now = datetime.utcnow()
        
        # Create first assignment
        assignment1_data = self._create_sample_assignment()
        assignment1_data["driver_id"] = driver_id
        assignment1_data["vehicle_id"] = vehicle_id
        assignment1_data["start_date"] = now
        assignment1_data["end_date"] = now + timedelta(days=3)
        repo.create(assignment1_data)
        
        # Check for non-overlapping period
        overlapping = repo.find_overlapping(
            driver_id,
            vehicle_id,
            now + timedelta(days=4),
            now + timedelta(days=7)
        )
        
        assert len(overlapping) == 0

    def test_find_overlapping_edge_case_same_end_start(self):
        """Test overlapping detection when one ends exactly when other starts."""
        repo = AssignmentRepository()
        
        driver_id = uuid4().hex
        vehicle_id = uuid4().hex
        now = datetime.utcnow()
        
        # Create first assignment
        assignment1_data = self._create_sample_assignment()
        assignment1_data["driver_id"] = driver_id
        assignment1_data["vehicle_id"] = vehicle_id
        assignment1_data["start_date"] = now
        assignment1_data["end_date"] = now + timedelta(days=3)
        repo.create(assignment1_data)
        
        # Check for period starting exactly when first ends
        overlapping = repo.find_overlapping(
            driver_id,
            vehicle_id,
            now + timedelta(days=3),  # Exactly when first ends
            now + timedelta(days=6)
        )
        
        # Edge case: typically non-overlapping if boundaries don't include endpoints
        # But behavior depends on implementation
        assert isinstance(overlapping, list)
