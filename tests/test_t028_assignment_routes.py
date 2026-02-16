"""T028: Assignment Routes Tests"""

import pytest
from datetime import datetime, timedelta
from uuid import uuid4
from fastapi.testclient import TestClient

from src.main import app
from src.utils.database import DatabaseConnection
from src.repositories.assignment_repository import AssignmentRepository
from src.repositories.driver_repository import DriverRepository
from src.repositories.vehicle_repository import VehicleRepository


class TestAssignmentRoutes:
    """Test suite for assignment API endpoints"""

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
        
        self.client = TestClient(app)
        self.driver_id = self._create_test_driver()
        self.vehicle_id = self._create_test_vehicle()
        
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

    def test_create_assignment_valid_201(self):
        """Test POST /api/v1/assignments returns 201 Created."""
        now = datetime.utcnow()
        payload = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat(),
            "status": "active"
        }
        
        response = self.client.post("/api/v1/assignments", json=payload)
        
        assert response.status_code == 201
        assert response.json()["id"] is not None

    def test_create_assignment_missing_required_400(self):
        """Test POST /api/v1/assignments with missing required field returns 400."""
        payload = {
            "driver_id": self.driver_id,
            # missing vehicle_id
            "start_date": datetime.utcnow().isoformat()
        }
        
        response = self.client.post("/api/v1/assignments", json=payload)
        
        assert response.status_code == 400

    def test_create_assignment_overlap_conflict_409(self):
        """Test POST /api/v1/assignments with overlap returns 409 Conflict."""
        now = datetime.utcnow()
        
        # Create first assignment
        payload1 = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat(),
            "end_date": (now + timedelta(days=3)).isoformat()
        }
        
        response1 = self.client.post("/api/v1/assignments", json=payload1)
        assert response1.status_code == 201
        
        # Try to create overlapping assignment
        payload2 = {
            "driver_id": self.driver_id,
            "vehicle_id": self._create_test_vehicle(),
            "start_date": (now + timedelta(hours=1)).isoformat(),
            "end_date": (now + timedelta(days=2)).isoformat()
        }
        
        response2 = self.client.post("/api/v1/assignments", json=payload2)
        
        assert response2.status_code == 409

    def test_get_assignments_list_200(self):
        """Test GET /api/v1/assignments returns 200 with list."""
        # Create 3 assignments
        for i in range(3):
            now = datetime.utcnow()
            driver_id = self._create_test_driver()
            vehicle_id = self._create_test_vehicle()
            payload = {
                "driver_id": driver_id,
                "vehicle_id": vehicle_id,
                "start_date": now.isoformat()
            }
            self.client.post("/api/v1/assignments", json=payload)
        
        response = self.client.get("/api/v1/assignments")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 3
        assert data["total"] == 3

    def test_get_assignments_with_limit_pagination(self):
        """Test GET /api/v1/assignments respects limit parameter."""
        # Create 5 assignments
        for i in range(5):
            now = datetime.utcnow()
            driver_id = self._create_test_driver()
            vehicle_id = self._create_test_vehicle()
            payload = {
                "driver_id": driver_id,
                "vehicle_id": vehicle_id,
                "start_date": now.isoformat()
            }
            self.client.post("/api/v1/assignments", json=payload)
        
        response = self.client.get("/api/v1/assignments?limit=2")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["total"] == 5

    def test_get_assignment_by_id_200(self):
        """Test GET /api/v1/assignments/{id} returns 200 with assignment."""
        now = datetime.utcnow()
        payload = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat()
        }
        
        create_response = self.client.post("/api/v1/assignments", json=payload)
        assignment_id = create_response.json()["id"]
        
        get_response = self.client.get(f"/api/v1/assignments/{assignment_id}")
        
        assert get_response.status_code == 200
        assert get_response.json()["id"] == assignment_id

    def test_get_assignment_invalid_id_400(self):
        """Test GET /api/v1/assignments/{id} with invalid UUID returns 400."""
        response = self.client.get("/api/v1/assignments/not_a_valid_uuid")
        
        assert response.status_code == 400

    def test_get_assignment_not_found_404(self):
        """Test GET /api/v1/assignments/{id} with nonexistent ID returns 404."""
        response = self.client.get(f"/api/v1/assignments/{uuid4().hex}")
        
        assert response.status_code == 404

    def test_update_assignment_200(self):
        """Test PUT /api/v1/assignments/{id} returns 200."""
        now = datetime.utcnow()
        payload = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat()
        }
        
        create_response = self.client.post("/api/v1/assignments", json=payload)
        assignment_id = create_response.json()["id"]
        
        update_payload = {"status": "completed"}
        update_response = self.client.put(
            f"/api/v1/assignments/{assignment_id}",
            json=update_payload
        )
        
        assert update_response.status_code == 200
        assert update_response.json()["status"] == "completed"

    def test_update_assignment_invalid_id_400(self):
        """Test PUT /api/v1/assignments/{id} with invalid UUID returns 400."""
        update_payload = {"status": "completed"}
        response = self.client.put(
            "/api/v1/assignments/not_a_valid_uuid",
            json=update_payload
        )
        
        assert response.status_code == 400

    def test_update_assignment_not_found_404(self):
        """Test PUT /api/v1/assignments/{id} with nonexistent ID returns 404."""
        update_payload = {"status": "completed"}
        response = self.client.put(
            f"/api/v1/assignments/{uuid4().hex}",
            json=update_payload
        )
        
        assert response.status_code == 404

    def test_update_assignment_invalid_status_400(self):
        """Test PUT /api/v1/assignments/{id} with invalid status returns 400."""
        now = datetime.utcnow()
        payload = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat()
        }
        
        create_response = self.client.post("/api/v1/assignments", json=payload)
        assignment_id = create_response.json()["id"]
        
        update_payload = {"status": "invalid_status"}
        update_response = self.client.put(
            f"/api/v1/assignments/{assignment_id}",
            json=update_payload
        )
        
        assert update_response.status_code == 400

    def test_delete_assignment_204(self):
        """Test DELETE /api/v1/assignments/{id} returns 204 No Content."""
        now = datetime.utcnow()
        payload = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat()
        }
        
        create_response = self.client.post("/api/v1/assignments", json=payload)
        assignment_id = create_response.json()["id"]
        
        delete_response = self.client.delete(f"/api/v1/assignments/{assignment_id}")
        
        assert delete_response.status_code == 204
        assert delete_response.content == b""

    def test_delete_assignment_invalid_id_400(self):
        """Test DELETE /api/v1/assignments/{id} with invalid UUID returns 400."""
        response = self.client.delete("/api/v1/assignments/not_a_valid_uuid")
        
        assert response.status_code == 400

    def test_delete_assignment_not_found_404(self):
        """Test DELETE /api/v1/assignments/{id} with nonexistent ID returns 404."""
        response = self.client.delete(f"/api/v1/assignments/{uuid4().hex}")
        
        assert response.status_code == 404

    def test_response_includes_driver_snapshot(self):
        """Test that assignment response includes driver snapshot."""
        now = datetime.utcnow()
        payload = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat()
        }
        
        response = self.client.post("/api/v1/assignments", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert "driver" in data
        assert data["driver"]["name"] == "Test Driver"

    def test_response_includes_vehicle_snapshot(self):
        """Test that assignment response includes vehicle snapshot."""
        now = datetime.utcnow()
        payload = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat()
        }
        
        response = self.client.post("/api/v1/assignments", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert "vehicle" in data
        assert data["vehicle"]["marca"] == "Toyota"

    def test_response_timestamps_iso8601(self):
        """Test that timestamps in response are ISO8601 formatted."""
        now = datetime.utcnow()
        payload = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat()
        }
        
        response = self.client.post("/api/v1/assignments", json=payload)
        data = response.json()
        
        # Check that timestamps are strings and end with Z
        assert isinstance(data["start_date"], str)
        assert isinstance(data["end_date"], str)
        assert isinstance(data["created_at"], str)
        assert isinstance(data["updated_at"], str)
        assert data["created_at"].endswith("Z")
        assert data["updated_at"].endswith("Z")

    def test_response_does_not_include_mongodb_id(self):
        """Test that response does not include MongoDB _id field."""
        now = datetime.utcnow()
        payload = {
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_date": now.isoformat()
        }
        
        response = self.client.post("/api/v1/assignments", json=payload)
        data = response.json()
        
        assert "_id" not in data
