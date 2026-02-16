"""
T016: Vehicle Integration Tests  
Tests the complete REST API endpoints including request validation,
response formatting, error handling, and HTTP status codes.
"""

import pytest
import os
from datetime import datetime
from uuid import uuid4

# Set test environment BEFORE any imports
os.environ["MONGODB_URL"] = os.getenv("MONGODB_TEST_URL", "mongodb://localhost:27017/vehicles_test")

# Reload config to pick up test environment
import importlib
import sys
if 'src.config' in sys.modules:
    importlib.reload(sys.modules['src.config'])
if 'src.main' in sys.modules:
    importlib.reload(sys.modules['src.main'])

from fastapi.testclient import TestClient
from src.main import app
from src.repositories.vehicle_repository import VehicleRepository


class TestVehicleIntegration:
    """Test suite for Vehicle API endpoints integration"""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test environment before each test"""
        self.client = TestClient(app)
        self.repo = VehicleRepository()
        # Clear test collection to start fresh
        try:
            self.repo.vehicles_collection.delete_many({})
        except Exception:
            pass
        yield
        # Cleanup after each test
        try:
            self.repo.vehicles_collection.delete_many({})
        except Exception:
            pass

    def _create_valid_payload(self, **overrides):
        """Helper to create valid vehicle creation payload"""
        payload = {
            "placa": "ABC" + str(uuid4().int % 1000).zfill(3),
            "numero_economico": "VEH" + str(uuid4().int % 10000).zfill(4),
            "marca": "Toyota",
            "modelo": "Hilux",
            "anno": 2020,
            "tipo_vehiculo": "RIGID_TRUCK",
            "capacidad_carga_kg": 1500,
            "peso_vacio_kg": 2500,
            "numero_serie": "SER" + str(uuid4().int % 100000).zfill(5),
            "poliza_seguro": "POL" + str(uuid4().int % 100000).zfill(5),
            "estado_vehiculo": "ACTIVE",
            "vigencia_seguro": "2030-12-31"
        }
        payload.update(overrides)
        return payload

    # TEST SUITE: POST /api/v1/vehicles
    def test_create_vehicle_201(self):
        """Test POST /api/v1/vehicles returns 201 Created"""
        payload = self._create_valid_payload()
        
        response = self.client.post("/api/v1/vehicles", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["placa"] == payload["placa"]

    def test_create_vehicle_missing_required_field_400(self):
        """Test POST with missing required field returns 400"""
        payload = self._create_valid_payload()
        del payload["placa"]
        
        response = self.client.post("/api/v1/vehicles", json=payload)
        
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data

    def test_create_vehicle_invalid_tipo_vehiculo_400(self):
        """Test POST with invalid tipo_vehiculo returns 400"""
        payload = self._create_valid_payload(tipo_vehiculo="INVALID_TYPE")
        
        response = self.client.post("/api/v1/vehicles", json=payload)
        
        assert response.status_code == 400

    def test_create_vehicle_invalid_estado_vehiculo_400(self):
        """Test POST with invalid estado_vehiculo returns 400"""
        payload = self._create_valid_payload(estado_vehiculo="UNKNOWN")
        
        response = self.client.post("/api/v1/vehicles", json=payload)
        
        assert response.status_code == 400

    def test_create_vehicle_duplicate_placa_409(self):
        """Test POST with duplicate placa returns 409 Conflict"""
        payload = self._create_valid_payload()
        
        # Create first vehicle
        response1 = self.client.post("/api/v1/vehicles", json=payload)
        assert response1.status_code == 201
        
        # Try to create with same placa
        response2 = self.client.post("/api/v1/vehicles", json=payload)
        
        assert response2.status_code == 409

    def test_create_vehicle_negative_capacity_400(self):
        """Test POST with negative capacity returns 400"""
        payload = self._create_valid_payload(capacidad_carga_kg=-1000)
        
        response = self.client.post("/api/v1/vehicles", json=payload)
        
        assert response.status_code == 400

    def test_create_vehicle_response_format(self):
        """Test that created vehicle response has correct format"""
        payload = self._create_valid_payload()
        
        response = self.client.post("/api/v1/vehicles", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        
        # Check required fields according to VehicleResponse schema
        required_fields = [
            "id", "placa", "numero_economico", "marca", "modelo",
            "anno", "tipo_vehiculo", "capacidad_carga_kg", "estado_vehiculo",
            "numero_serie", "poliza_seguro", "vigencia_seguro", "fecha_alta"
        ]
        for field in required_fields:
            assert field in data

    def test_create_vehicle_excludes_mongodb_id(self):
        """Test that response does not include MongoDB _id"""
        payload = self._create_valid_payload()
        
        response = self.client.post("/api/v1/vehicles", json=payload)
        
        data = response.json()
        assert "_id" not in data

    # TEST SUITE: GET /api/v1/vehicles/{id}
    def test_get_vehicle_200(self):
        """Test GET /api/v1/vehicles/{id} returns 200 OK"""
        # Create vehicle first
        payload = self._create_valid_payload()
        create_response = self.client.post("/api/v1/vehicles", json=payload)
        vehicle_id = create_response.json()["id"]
        
        response = self.client.get(f"/api/v1/vehicles/{vehicle_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == vehicle_id
        assert data["placa"] == payload["placa"]

    def test_get_vehicle_not_found_404(self):
        """Test GET with non-existent ID returns 404"""
        fake_id = uuid4().hex
        
        response = self.client.get(f"/api/v1/vehicles/{fake_id}")
        
        assert response.status_code == 404

    def test_get_vehicle_invalid_id_400(self):
        """Test GET with invalid UUID format returns 400"""
        response = self.client.get("/api/v1/vehicles/not_a_valid_uuid")
        
        assert response.status_code == 400

    def test_get_vehicle_case_insensitive_id(self):
        """Test that vehicle ID lookup is case-insensitive"""
        # Create vehicle
        payload = self._create_valid_payload()
        create_response = self.client.post("/api/v1/vehicles", json=payload)
        vehicle_id = create_response.json()["id"]
        
        # Get with uppercase ID
        response = self.client.get(f"/api/v1/vehicles/{vehicle_id.upper()}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["placa"] == payload["placa"]

    # TEST SUITE: GET /api/v1/vehicles
    def test_list_vehicles_200(self):
        """Test GET /api/v1/vehicles returns 200 OK"""
        # Create a few vehicles
        for _ in range(3):
            payload = self._create_valid_payload()
            self.client.post("/api/v1/vehicles", json=payload)
        
        response = self.client.get("/api/v1/vehicles")
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert len(data["items"]) == 3

    def test_list_vehicles_empty_200(self):
        """Test GET /api/v1/vehicles on empty collection returns 200"""
        response = self.client.get("/api/v1/vehicles")
        
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0

    def test_list_vehicles_with_limit(self):
        """Test list vehicles with limit parameter"""
        # Create 5 vehicles
        for _ in range(5):
            payload = self._create_valid_payload()
            self.client.post("/api/v1/vehicles", json=payload)
        
        response = self.client.get("/api/v1/vehicles?limit=2")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["total"] == 5

    def test_list_vehicles_with_offset(self):
        """Test list vehicles with offset parameter"""
        # Create 5 vehicles
        ids1 = []
        ids2 = []
        for _ in range(5):
            payload = self._create_valid_payload()
            response = self.client.post("/api/v1/vehicles", json=payload)
            vehicle_id = response.json()["id"]
            if len(ids1) < 2:
                ids1.append(vehicle_id)
            else:
                ids2.append(vehicle_id)
        
        response1 = self.client.get("/api/v1/vehicles?limit=2&offset=0")
        response2 = self.client.get("/api/v1/vehicles?limit=2&offset=2")
        
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        data1 = response1.json()
        data2 = response2.json()
        
        # Verify different results
        assert data1["items"][0]["id"] != data2["items"][0]["id"]

    def test_list_vehicles_pagination_response(self):
        """Test that list response includes pagination info"""
        payload = self._create_valid_payload()
        self.client.post("/api/v1/vehicles", json=payload)
        
        response = self.client.get("/api/v1/vehicles?limit=10&offset=0")
        
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "limit" in data
        assert "offset" in data
        assert data["limit"] == 10
        assert data["offset"] == 0

    # TEST SUITE: PUT /api/v1/vehicles/{id}
    def test_update_vehicle_200(self):
        """Test PUT /api/v1/vehicles/{id} returns 200 OK"""
        # Create vehicle
        payload = self._create_valid_payload()
        create_response = self.client.post("/api/v1/vehicles", json=payload)
        vehicle_id = create_response.json()["id"]
        
        # Update
        update_payload = {"estado_vehiculo": "IN_MAINTENANCE"}
        response = self.client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data["estado_vehiculo"] == "IN_MAINTENANCE"

    def test_update_vehicle_not_found_404(self):
        """Test PUT with non-existent ID returns 404"""
        fake_id = uuid4().hex
        update_payload = {"estado_vehiculo": "IN_MAINTENANCE"}
        
        response = self.client.put(f"/api/v1/vehicles/{fake_id}", json=update_payload)
        
        assert response.status_code == 404

    def test_update_vehicle_invalid_id_400(self):
        """Test PUT with invalid UUID format returns 400"""
        update_payload = {"estado_vehiculo": "IN_MAINTENANCE"}
        
        response = self.client.put("/api/v1/vehicles/invalid_id", json=update_payload)
        
        assert response.status_code == 400

    def test_update_vehicle_invalid_status_400(self):
        """Test PUT with invalid status returns 400"""
        # Create vehicle
        payload = self._create_valid_payload()
        create_response = self.client.post("/api/v1/vehicles", json=payload)
        vehicle_id = create_response.json()["id"]
        
        # Try to update with invalid status
        update_payload = {"estado_vehiculo": "INVALID_STATUS"}
        response = self.client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_payload)
        
        assert response.status_code == 400

    def test_update_vehicle_multiple_fields(self):
        """Test updating multiple fields at once"""
        payload = self._create_valid_payload()
        create_response = self.client.post("/api/v1/vehicles", json=payload)
        vehicle_id = create_response.json()["id"]
        
        update_payload = {
            "estado_vehiculo": "IN_MAINTENANCE",
            "capacidad_carga_kg": 2000
        }
        response = self.client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data["estado_vehiculo"] == "IN_MAINTENANCE"
        assert data["capacidad_carga_kg"] == 2000

    # TEST SUITE: DELETE /api/v1/vehicles/{id}
    def test_delete_vehicle_204(self):
        """Test DELETE /api/v1/vehicles/{id} returns 204 No Content"""
        # Create vehicle
        payload = self._create_valid_payload()
        create_response = self.client.post("/api/v1/vehicles", json=payload)
        vehicle_id = create_response.json()["id"]
        
        response = self.client.delete(f"/api/v1/vehicles/{vehicle_id}")
        
        assert response.status_code == 204

    def test_delete_vehicle_not_found_404(self):
        """Test DELETE with non-existent ID returns 404"""
        fake_id = uuid4().hex
        
        response = self.client.delete(f"/api/v1/vehicles/{fake_id}")
        
        assert response.status_code == 404

    def test_delete_vehicle_invalid_id_400(self):
        """Test DELETE with invalid UUID format returns 400"""
        response = self.client.delete("/api/v1/vehicles/invalid_id")
        
        assert response.status_code == 400

    def test_delete_vehicle_makes_unavailable(self):
        """Test that deleted vehicle cannot be retrieved"""
        # Create vehicle
        payload = self._create_valid_payload()
        create_response = self.client.post("/api/v1/vehicles", json=payload)
        vehicle_id = create_response.json()["id"]
        
        # Delete
        delete_response = self.client.delete(f"/api/v1/vehicles/{vehicle_id}")
        assert delete_response.status_code == 204
        
        # Try to get
        get_response = self.client.get(f"/api/v1/vehicles/{vehicle_id}")
        
        assert get_response.status_code == 404

    # TEST SUITE: Response Format and Fields
    def test_response_timestamps_are_iso8601(self):
        """Test that all timestamps in response are ISO8601 format"""
        payload = self._create_valid_payload()
        response = self.client.post("/api/v1/vehicles", json=payload)
        data = response.json()
        
        # Check that fecha_alta is in ISO8601 format
        assert isinstance(data["fecha_alta"], str)
        assert "T" in data["fecha_alta"]
        # Check that vigencia_seguro is in ISO format
        assert isinstance(data["vigencia_seguro"], str)
        assert "-" in data["vigencia_seguro"]

    def test_response_no_mongodb_fields(self):
        """Test that response excludes MongoDB internal fields"""
        payload = self._create_valid_payload()
        response = self.client.post("/api/v1/vehicles", json=payload)
        data = response.json()
        
        assert "_id" not in data
        assert "__v" not in data

    def test_error_response_format(self):
        """Test that error responses have consistent format"""
        fake_id = uuid4().hex
        
        response = self.client.get(f"/api/v1/vehicles/{fake_id}")
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data

    # TEST SUITE: Complete Workflows
    def test_create_list_get_update_delete_workflow(self):
        """Test complete CRUD workflow"""
        # Create
        payload = self._create_valid_payload()
        create_response = self.client.post("/api/v1/vehicles", json=payload)
        assert create_response.status_code == 201
        vehicle_id = create_response.json()["id"]
        
        # List
        list_response = self.client.get("/api/v1/vehicles")
        assert list_response.status_code == 200
        assert len(list_response.json()["items"]) >= 1
        
        # Get
        get_response = self.client.get(f"/api/v1/vehicles/{vehicle_id}")
        assert get_response.status_code == 200
        
        # Update
        update_payload = {"estado_vehiculo": "IN_MAINTENANCE"}
        update_response = self.client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_payload)
        assert update_response.status_code == 200
        assert update_response.json()["estado_vehiculo"] == "IN_MAINTENANCE"
        
        # Delete
        delete_response = self.client.delete(f"/api/v1/vehicles/{vehicle_id}")
        assert delete_response.status_code == 204
        
        # Verify deleted
        final_get = self.client.get(f"/api/v1/vehicles/{vehicle_id}")
        assert final_get.status_code == 404

    def test_multiple_vehicles_crud(self):
        """Test CRUD operations on multiple vehicles"""
        vehicles = []
        
        # Create 3 vehicles
        for _ in range(3):
            payload = self._create_valid_payload()
            response = self.client.post("/api/v1/vehicles", json=payload)
            vehicles.append(response.json())
        
        # Verify all in list
        list_response = self.client.get("/api/v1/vehicles")
        assert len(list_response.json()["items"]) == 3
        
        # Update all
        for vehicle in vehicles:
            update_payload = {"estado_vehiculo": "IN_MAINTENANCE"}
            response = self.client.put(f"/api/v1/vehicles/{vehicle['id']}", json=update_payload)
            assert response.status_code == 200
        
        # Verify all updated
        for vehicle in vehicles:
            get_response = self.client.get(f"/api/v1/vehicles/{vehicle['id']}")
            assert get_response.json()["estado_vehiculo"] == "IN_MAINTENANCE"
        
        # Delete all
        for vehicle in vehicles:
            delete_response = self.client.delete(f"/api/v1/vehicles/{vehicle['id']}")
            assert delete_response.status_code == 204
        
        # Verify all deleted
        final_list = self.client.get("/api/v1/vehicles")
        assert len(final_list.json()["items"]) == 0
