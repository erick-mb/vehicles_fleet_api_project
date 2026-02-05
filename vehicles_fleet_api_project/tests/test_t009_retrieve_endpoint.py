"""
RED PHASE: T009 - Implement GET /api/v1/vehicles/{id} (Retrieve Endpoint)

Failing tests based on T009 acceptance criteria.

Acceptance Criteria to verify:
- Endpoint accessible at GET /api/v1/vehicles/{id}
- Returns 200 OK with vehicle object when found
- Returns 404 Not Found with error message when vehicle doesn't exist
- Returns 400 Bad Request for invalid ObjectId format
- Response schema matches VehicleResponse
- Error responses follow standard error format
"""

import pytest
from bson import ObjectId
from fastapi.testclient import TestClient


class TestT009RetrieveEndpoint:
    """Test suite for T009: GET /api/v1/vehicles/{id} endpoint"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        from src.main import app
        return TestClient(app)

    @pytest.fixture
    def setup_vehicle(self):
        """Create a test vehicle"""
        from src.services.vehicle_service import VehicleService
        from src.repositories.vehicle_repository import VehicleRepository
        from src.utils.database import DatabaseConnection

        # Ensure database is connected
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()

        # Clear collection
        repo = VehicleRepository()
        repo.vehicles_collection.delete_many({})

        service = VehicleService()

        vehicle_data = {
            "placa": "ABC123",
            "numero_economico": "ECO-001",
            "marca": "Freightliner",
            "modelo": "Cascadia",
            "anno": 2021,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "capacidad_carga_kg": 28500.0,
            "numero_serie": "VIN-001",
            "estado_vehiculo": "ACTIVE",
            "poliza_seguro": "POL-001",
            "vigencia_seguro": "2026-12-31",
        }
        vehicle = service.create_vehicle(vehicle_data)
        return vehicle

    def test_endpoint_exists(self, client, setup_vehicle):
        """Verify GET /api/v1/vehicles/{id} endpoint exists"""
        response = client.get(f"/api/v1/vehicles/{setup_vehicle['id']}")
        assert response.status_code in [200, 404, 500]  # Not 405 Method Not Allowed

    def test_retrieve_vehicle_returns_200_ok(self, client, setup_vehicle):
        """Verify endpoint returns 200 OK when vehicle found"""
        response = client.get(f"/api/v1/vehicles/{setup_vehicle['id']}")
        assert response.status_code == 200

    def test_retrieve_vehicle_returns_vehicle_object(self, client, setup_vehicle):
        """Verify endpoint returns vehicle object with correct data"""
        response = client.get(f"/api/v1/vehicles/{setup_vehicle['id']}")
        data = response.json()

        assert data["id"] == setup_vehicle["id"]
        assert data["placa"] == "ABC123"
        assert data["numero_economico"] == "ECO-001"

    def test_retrieve_vehicle_returns_response_schema(self, client, setup_vehicle):
        """Verify response matches VehicleResponse schema"""
        response = client.get(f"/api/v1/vehicles/{setup_vehicle['id']}")
        data = response.json()

        # Check all required VehicleResponse fields
        required_fields = [
            "id", "placa", "numero_economico", "marca", "modelo",
            "anno", "tipo_vehiculo", "capacidad_carga_kg", "numero_serie",
            "estado_vehiculo", "poliza_seguro", "vigencia_seguro"
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"

    def test_retrieve_nonexistent_vehicle_returns_404(self, client):
        """Verify endpoint returns 404 when vehicle doesn't exist"""
        fake_id = str(ObjectId())
        response = client.get(f"/api/v1/vehicles/{fake_id}")
        assert response.status_code == 404

    def test_retrieve_nonexistent_vehicle_error_format(self, client):
        """Verify 404 response follows standard error format"""
        fake_id = str(ObjectId())
        response = client.get(f"/api/v1/vehicles/{fake_id}")
        data = response.json()

        assert "detail" in data or "message" in data
        assert response.status_code == 404

    def test_retrieve_invalid_objectid_returns_400(self, client):
        """Verify endpoint returns 400 for invalid ObjectId format"""
        response = client.get("/api/v1/vehicles/invalid-id-format")
        assert response.status_code == 400

    def test_retrieve_invalid_objectid_error_format(self, client):
        """Verify 400 response follows standard error format"""
        response = client.get("/api/v1/vehicles/invalid-id-format")
        data = response.json()

        assert "detail" in data or "message" in data
        assert response.status_code == 400

    def test_retrieve_vehicle_all_fields_present(self, client, setup_vehicle):
        """Verify retrieved vehicle has all expected fields"""
        response = client.get(f"/api/v1/vehicles/{setup_vehicle['id']}")
        data = response.json()

        # Core fields
        assert "id" in data
        assert "placa" in data
        assert "numero_economico" in data
        assert "marca" in data
        assert "modelo" in data
        assert "anno" in data
        assert "tipo_vehiculo" in data
        assert "capacidad_carga_kg" in data
        assert "numero_serie" in data
        assert "estado_vehiculo" in data
        assert "poliza_seguro" in data
        assert "vigencia_seguro" in data

    def test_retrieve_vehicle_field_types(self, client, setup_vehicle):
        """Verify retrieved vehicle fields have correct types"""
        response = client.get(f"/api/v1/vehicles/{setup_vehicle['id']}")
        data = response.json()

        assert isinstance(data["id"], str)
        assert isinstance(data["placa"], str)
        assert isinstance(data["numero_economico"], str)
        assert isinstance(data["anno"], int)
        assert isinstance(data["capacidad_carga_kg"], (int, float))

    def test_retrieve_vehicle_correct_values(self, client, setup_vehicle):
        """Verify retrieved vehicle has correct values"""
        response = client.get(f"/api/v1/vehicles/{setup_vehicle['id']}")
        data = response.json()

        assert data["placa"] == "ABC123"
        assert data["numero_economico"] == "ECO-001"
        assert data["marca"] == "Freightliner"
        assert data["modelo"] == "Cascadia"
        assert data["anno"] == 2021
        assert data["tipo_vehiculo"] == "TRACTOR_TRUCK"
        assert data["capacidad_carga_kg"] == 28500.0
        assert data["numero_serie"] == "VIN-001"
        assert data["estado_vehiculo"] == "ACTIVE"
        assert data["poliza_seguro"] == "POL-001"
        assert data["vigencia_seguro"] == "2026-12-31"

