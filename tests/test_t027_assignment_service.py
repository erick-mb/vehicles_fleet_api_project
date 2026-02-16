"""T027: Assignment Service Tests"""

import pytest
from datetime import datetime, timedelta
from uuid import uuid4

from src.services.assignment_service import AssignmentService
from src.models.schemas import (
    AssignmentCreateRequest,
    AssignmentUpdateRequest,
)
from src.utils.errors import NotFoundError, ValidationError, ConflictError
from src.utils.database import DatabaseConnection
from src.repositories.assignment_repository import AssignmentRepository
from src.repositories.driver_repository import DriverRepository
from src.repositories.vehicle_repository import VehicleRepository


class TestAssignmentService:
    """Test suite for assignment service operations"""

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        # Clean up collections
        assignment_repo = AssignmentRepository()
        driver_repo = DriverRepository()
        vehicle_repo = VehicleRepository()
        
        assignment_repo.assignments_collection.delete_many({})
        driver_repo.drivers_collection.delete_many({})
        vehicle_repo.vehicles_collection.delete_many({})
        
        yield
        
        assignment_repo.assignments_collection.delete_many({})
        driver_repo.drivers_collection.delete_many({})
        vehicle_repo.vehicles_collection.delete_many({})

    def _create_test_driver(self):
        """Helper to create a test driver"""
        driver_repo = DriverRepository()
        driver_id = uuid4().hex
        
        driver_data = {
            "id": driver_id,
            "name": "Test Driver",
            "license_number": "DL" + uuid4().hex[:8].upper(),
            "phone": "555" + uuid4().hex[:10],
            "email": "driver" + uuid4().hex[:8] + "@test.com",
            "status": "active",
            "license_expiration_date": (datetime.utcnow() + timedelta(days=365)).isoformat(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        driver_repo.create(driver_data)
        return driver_id

    def _create_test_vehicle(self):
        """Helper to create a test vehicle"""
        vehicle_repo = VehicleRepository()
        vehicle_id = uuid4().hex
        
        vehicle_data = {
            "id": vehicle_id,
            "placa": "ABC" + str(uuid4().int % 1000).zfill(3),
            "numero_economico": "VEH" + str(uuid4().int % 10000).zfill(4),
            "marca": "Toyota",
            "modelo": "Hilux",
            "anno": 2020,
            "tipo_vehiculo": "RIGID_TRUCK",
            "capacidad_carga_kg": 1500,
            "numero_serie": "VIN" + uuid4().hex[:8].upper(),
            "estado_vehiculo": "ACTIVE",
            "poliza_seguro": "POL" + uuid4().hex[:8].upper(),
            "vigencia_seguro": (datetime.utcnow() + timedelta(days=365)).isoformat(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        vehicle_repo.create(vehicle_data)
        return vehicle_id

    def test_create_assignment_valid(self):
        """Test creating an assignment with valid data."""
        driver_id = self._create_test_driver()
        vehicle_id = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        request_data = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id,
            "start_date": now.isoformat(),
            "status": "active"
        }
        
        result = service.create_assignment(request_data)
        
        assert result["id"] is not None
        assert result["driver_id"] == driver_id
        assert result["vehicle_id"] == vehicle_id
        assert result["driver"]["name"] == "Test Driver"
        assert result["vehicle"]["marca"] == "Toyota"

    def test_create_assignment_auto_generates_end_date(self):
        """Test that create auto-generates end_date if not provided."""
        driver_id = self._create_test_driver()
        vehicle_id = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        request_data = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id,
            "start_date": now.isoformat()
            # no end_date
        }
        
        result = service.create_assignment(request_data)
        
        assert result["end_date"] is not None
        # Should be around 3 days after start
        assert result["end_date"] > result["start_date"]

    def test_create_assignment_detects_overlap_driver(self):
        """Test that create detects overlapping driver assignments."""
        driver_id = self._create_test_driver()
        vehicle_id1 = self._create_test_vehicle()
        vehicle_id2 = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        
        # Create first assignment
        request_data1 = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id1,
            "start_date": now.isoformat(),
            "end_date": (now + timedelta(days=3)).isoformat()
        }
        created = service.create_assignment(request_data1)
        
        # Try to create overlapping assignment for same driver
        request_data2 = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id2,
            "start_date": (now + timedelta(hours=1)).isoformat(),
            "end_date": (now + timedelta(days=2)).isoformat()
        }
        
        # Should raise ConflictError or ValidationError about overlap
        with pytest.raises((ConflictError, ValidationError)):
            service.create_assignment(request_data2)

    def test_get_assignment(self):
        """Test retrieving an assignment."""
        driver_id = self._create_test_driver()
        vehicle_id = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        request_data = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id,
            "start_date": now.isoformat()
        }
        created = service.create_assignment(request_data)
        
        retrieved = service.get_assignment(created["id"])
        
        assert retrieved["id"] == created["id"]
        assert retrieved["driver"]["name"] == "Test Driver"

    def test_get_assignment_not_found(self):
        """Test that getting nonexistent assignment raises NotFoundError."""
        service = AssignmentService()
        
        with pytest.raises(NotFoundError):
            service.get_assignment(uuid4().hex)

    def test_list_assignments(self):
        """Test listing assignments."""
        service = AssignmentService()
        
        # Create 3 assignments
        for i in range(3):
            driver_id = self._create_test_driver()
            vehicle_id = self._create_test_vehicle()
            
            now = datetime.utcnow()
            request_data = {
                "driver_id": driver_id,
                "vehicle_id": vehicle_id,
                "start_date": now.isoformat()
            }
            service.create_assignment(request_data)
        
        assignments, total = service.list_assignments(limit=10, offset=0)
        
        assert len(assignments) == 3
        assert total == 3

    def test_update_assignment(self):
        """Test updating an assignment."""
        driver_id = self._create_test_driver()
        vehicle_id = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        request_data = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id,
            "start_date": now.isoformat()
        }
        created = service.create_assignment(request_data)
        
        # Update status
        update_data = {"status": "completed"}
        updated = service.update_assignment(created["id"], update_data)
        
        assert updated["status"] == "completed"
        assert updated["id"] == created["id"]

    def test_update_nonexistent_raises_not_found(self):
        """Test that updating nonexistent raises NotFoundError."""
        service = AssignmentService()
        
        with pytest.raises(NotFoundError):
            service.update_assignment(uuid4().hex, {"status": "completed"})

    def test_delete_assignment(self):
        """Test deleting an assignment."""
        driver_id = self._create_test_driver()
        vehicle_id = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        request_data = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id,
            "start_date": now.isoformat()
        }
        created = service.create_assignment(request_data)
        
        result = service.delete_assignment(created["id"])
        
        assert result is True
        
        with pytest.raises(NotFoundError):
            service.get_assignment(created["id"])

    def test_delete_nonexistent_raises_not_found(self):
        """Test that deleting nonexistent raises NotFoundError."""
        service = AssignmentService()
        
        with pytest.raises(NotFoundError):
            service.delete_assignment(uuid4().hex)

    def test_timestamps_converted_to_iso8601(self):
        """Test that timestamp responses are ISO8601 formatted strings."""
        driver_id = self._create_test_driver()
        vehicle_id = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        request_data = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id,
            "start_date": now.isoformat()
        }
        result = service.create_assignment(request_data)
        
        # Check that timestamps are strings (ISO8601)
        assert isinstance(result["start_date"], str)
        assert isinstance(result["end_date"], str)
        assert isinstance(result["created_at"], str)
        assert isinstance(result["updated_at"], str)
        
        # Check that they end with 'Z' (UTC indicator)
        assert result["created_at"].endswith('Z')
        assert result["updated_at"].endswith('Z')

    def test_response_excludes_id_field(self):
        """Test that responses exclude MongoDB _id field."""
        driver_id = self._create_test_driver()
        vehicle_id = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        request_data = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id,
            "start_date": now.isoformat()
        }
        result = service.create_assignment(request_data)
        
        # Should not have _id field
        assert "_id" not in result

    def test_driver_snapshot_included_in_response(self):
        """Test that response includes driver snapshot."""
        driver_id = self._create_test_driver()
        vehicle_id = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        request_data = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id,
            "start_date": now.isoformat()
        }
        result = service.create_assignment(request_data)
        
        assert "driver" in result
        assert result["driver"]["name"] == "Test Driver"

    def test_vehicle_snapshot_included_in_response(self):
        """Test that response includes vehicle snapshot."""
        driver_id = self._create_test_driver()
        vehicle_id = self._create_test_vehicle()
        service = AssignmentService()
        
        now = datetime.utcnow()
        request_data = {
            "driver_id": driver_id,
            "vehicle_id": vehicle_id,
            "start_date": now.isoformat()
        }
        result = service.create_assignment(request_data)
        
        assert "vehicle" in result
        assert result["vehicle"]["marca"] == "Toyota"
