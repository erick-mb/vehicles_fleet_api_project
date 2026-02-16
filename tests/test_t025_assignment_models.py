"""T025: Assignment Data Models and Schemas Tests"""

import pytest
from datetime import datetime, timedelta
from pydantic import ValidationError

from src.models.schemas import (
    AssignmentStatus,
    AssignmentCreateRequest,
    AssignmentUpdateRequest,
    AssignmentResponse,
    DriverSnapshot,
    VehicleSnapshot,
)


class TestAssignmentStatus:
    """Test suite for AssignmentStatus enum"""

    def test_assignment_status_values(self):
        """Test that AssignmentStatus has correct enum values."""
        assert hasattr(AssignmentStatus, "ACTIVE")
        assert hasattr(AssignmentStatus, "COMPLETED")
        assert hasattr(AssignmentStatus, "CANCELLED")

    def test_assignment_status_count(self):
        """Test that AssignmentStatus has exactly 3 values."""
        assert len(list(AssignmentStatus)) == 3


class TestDriverSnapshot:
    """Test suite for DriverSnapshot schema"""

    def test_driver_snapshot_required_fields(self):
        """Test that DriverSnapshot requires name and license_number."""
        # Missing name and license_number
        with pytest.raises(ValidationError):
            DriverSnapshot(status="active")

    def test_driver_snapshot_creation_with_required(self):
        """Test creating driver snapshot with required fields."""
        snapshot = DriverSnapshot(
            name="John Doe",
            license_number="DL12345678",
            status="active"
        )
        assert snapshot.name == "John Doe"
        assert snapshot.license_number == "DL12345678"

    def test_driver_snapshot_email_optional(self):
        """Test that email is optional in DriverSnapshot."""
        snapshot = DriverSnapshot(
            name="John Doe",
            license_number="DL12345678",
            status="active"
        )
        assert snapshot.email is None

    def test_driver_snapshot_status_required(self):
        """Test that status is required in DriverSnapshot."""
        with pytest.raises(ValidationError):
            DriverSnapshot(
                name="John Doe",
                license_number="DL12345678"
                # missing status
            )


class TestVehicleSnapshot:
    """Test suite for VehicleSnapshot schema"""

    def test_vehicle_snapshot_required_fields(self):
        """Test that VehicleSnapshot requires all fields."""
        # Missing fields
        with pytest.raises(ValidationError):
            VehicleSnapshot(marca="Toyota")

    def test_vehicle_snapshot_creation(self):
        """Test creating vehicle snapshot with all fields."""
        snapshot = VehicleSnapshot(
            marca="Toyota",
            modelo="Hilux",
            tipo_vehiculo="RIGID_TRUCK",
            estado_vehiculo="ACTIVE"
        )
        assert snapshot.marca == "Toyota"
        assert snapshot.modelo == "Hilux"

    def test_vehicle_snapshot_all_fields_required(self):
        """Test that all VehicleSnapshot fields are required."""
        with pytest.raises(ValidationError):
            VehicleSnapshot(
                marca="Toyota",
                modelo="Hilux"
                # missing tipo_vehiculo and estado_vehiculo
            )


class TestAssignmentCreateRequest:
    """Test suite for AssignmentCreateRequest schema"""

    def test_create_assignment_request_minimal(self):
        """Test creating assignment request with minimal fields."""
        now = datetime.utcnow().isoformat()
        request = AssignmentCreateRequest(
            driver_id="a" * 32,
            vehicle_id="b" * 32,
            start_date=now
        )
        assert request.driver_id == "a" * 32
        assert request.vehicle_id == "b" * 32
        assert request.start_date == now
        assert request.end_date is None  # Optional
        assert request.status is None  # Optional

    def test_create_assignment_request_full(self):
        """Test creating assignment request with all fields."""
        now = datetime.utcnow().isoformat()
        future = (datetime.utcnow() + timedelta(days=3)).isoformat()
        request = AssignmentCreateRequest(
            driver_id="a" * 32,
            vehicle_id="b" * 32,
            start_date=now,
            end_date=future,
            status="active"
        )
        assert request.end_date == future
        assert request.status == "active"

    def test_create_assignment_request_missing_driver_id(self):
        """Test that driver_id is required."""
        with pytest.raises(ValidationError):
            AssignmentCreateRequest(
                vehicle_id="b" * 32,
                start_date=datetime.utcnow().isoformat()
            )

    def test_create_assignment_request_missing_vehicle_id(self):
        """Test that vehicle_id is required."""
        with pytest.raises(ValidationError):
            AssignmentCreateRequest(
                driver_id="a" * 32,
                start_date=datetime.utcnow().isoformat()
            )

    def test_create_assignment_request_missing_start_date(self):
        """Test that start_date is required."""
        with pytest.raises(ValidationError):
            AssignmentCreateRequest(
                driver_id="a" * 32,
                vehicle_id="b" * 32
            )


class TestAssignmentUpdateRequest:
    """Test suite for AssignmentUpdateRequest schema"""

    def test_update_assignment_request_all_optional(self):
        """Test that all fields are optional in update request."""
        request = AssignmentUpdateRequest()
        assert request.status is None
        assert request.start_date is None
        assert request.end_date is None

    def test_update_assignment_request_status_only(self):
        """Test updating only status."""
        request = AssignmentUpdateRequest(status="completed")
        assert request.status == "completed"
        assert request.start_date is None
        assert request.end_date is None

    def test_update_assignment_request_dates_only(self):
        """Test updating only dates."""
        now = datetime.utcnow().isoformat()
        future = (datetime.utcnow() + timedelta(days=5)).isoformat()
        request = AssignmentUpdateRequest(
            start_date=now,
            end_date=future
        )
        assert request.start_date == now
        assert request.end_date == future
        assert request.status is None

    def test_update_assignment_request_invalid_status(self):
        """Test that invalid status value raises error."""
        with pytest.raises(ValidationError):
            AssignmentUpdateRequest(status="invalid_status")


class TestAssignmentResponse:
    """Test suite for AssignmentResponse schema"""

    def test_assignment_response_creation(self):
        """Test creating assignment response."""
        now = datetime.utcnow().isoformat()
        future = (datetime.utcnow() + timedelta(days=3)).isoformat()
        
        driver_snapshot = DriverSnapshot(
            name="John Doe",
            license_number="DL12345678",
            status="active"
        )
        vehicle_snapshot = VehicleSnapshot(
            marca="Toyota",
            modelo="Hilux",
            tipo_vehiculo="RIGID_TRUCK",
            estado_vehiculo="ACTIVE"
        )
        
        response = AssignmentResponse(
            id="c" * 32,
            driver_id="a" * 32,
            vehicle_id="b" * 32,
            driver=driver_snapshot,
            vehicle=vehicle_snapshot,
            start_date=now,
            end_date=future,
            status="active",
            created_at=now,
            updated_at=now
        )
        
        assert response.id == "c" * 32
        assert response.driver.name == "John Doe"

    def test_assignment_response_requires_all_fields(self):
        """Test that AssignmentResponse requires all fields."""
        with pytest.raises(ValidationError):
            AssignmentResponse(
                id="c" * 32,
                driver_id="a" * 32
                # Missing many required fields
            )

    def test_assignment_response_status_validation(self):
        """Test that status is validated in response."""
        with pytest.raises(ValidationError):
            AssignmentResponse(
                id="c" * 32,
                driver_id="a" * 32,
                vehicle_id="b" * 32,
                driver=DriverSnapshot(
                    name="John",
                    license_number="DL123",
                    status="active"
                ),
                vehicle=VehicleSnapshot(
                    marca="Toyota",
                    modelo="Hilux",
                    tipo_vehiculo="Pickup",
                    estado_vehiculo="ACTIVE"
                ),
                start_date=datetime.utcnow().isoformat(),
                end_date=(datetime.utcnow() + timedelta(days=3)).isoformat(),
                status="invalid_status",  # Invalid
                created_at=datetime.utcnow().isoformat(),
                updated_at=datetime.utcnow().isoformat()
            )
