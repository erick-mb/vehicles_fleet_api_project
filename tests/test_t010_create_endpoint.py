"""
RED PHASE: T010 - Implement POST /api/v1/vehicles (Create Endpoint)

Failing tests based on T010 acceptance criteria.

Acceptance Criteria to verify:
- Endpoint accessible at POST /api/v1/vehicles
- Accepts VehicleCreateRequest JSON payload
- Returns 201 Created with newly created vehicle object (including _id)
- Returns 400 Bad Request with field-level errors if validation fails
- Validates all required fields before database insert
- Returns 400 if numero_economico or placa already exists
- fecha_alta auto-set to current UTC timestamp
- Response schema matches VehicleResponse
"""

import pytest
from fastapi.testclient import TestClient


class TestT010CreateEndpoint:
    """Test suite for T010: POST /api/v1/vehicles endpoint"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        from src.main import app
        return TestClient(app)

    @pytest.fixture
    def setup_database(self):
        """Setup database"""
        from src.repositories.vehicle_repository import VehicleRepository
        from src.utils.database import DatabaseConnection

        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()

        repo = VehicleRepository()
        repo.vehicles_collection.delete_many({})

    @pytest.fixture
    def valid_vehicle_data(self):
        """Valid vehicle data for creation"""
        return {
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

    def test_endpoint_exists(self, client, setup_database):
        """Verify POST /api/v1/vehicles endpoint exists"""
        response = client.post("/api/v1/vehicles", json={})
        assert response.status_code in [400, 422, 500]  # Not 405 Method Not Allowed

    def test_create_vehicle_returns_201_created(self, client, setup_database, valid_vehicle_data):
        """Verify endpoint returns 201 Created on success"""
        response = client.post("/api/v1/vehicles", json=valid_vehicle_data)
        assert response.status_code == 201

    def test_create_vehicle_returns_vehicle_object(self, client, setup_database, valid_vehicle_data):
        """Verify endpoint returns created vehicle object"""
        response = client.post("/api/v1/vehicles", json=valid_vehicle_data)
        data = response.json()

        assert "id" in data
        assert data["placa"] == "ABC123"
        assert data["numero_economico"] == "ECO-001"

    def test_create_vehicle_returns_response_schema(self, client, setup_database, valid_vehicle_data):
        """Verify response matches VehicleResponse schema"""
        response = client.post("/api/v1/vehicles", json=valid_vehicle_data)
        data = response.json()

        required_fields = [
            "id", "placa", "numero_economico", "marca", "modelo",
            "anno", "tipo_vehiculo", "capacidad_carga_kg", "numero_serie",
            "estado_vehiculo", "poliza_seguro", "vigencia_seguro"
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"

    def test_create_vehicle_sets_fecha_alta(self, client, setup_database, valid_vehicle_data):
        """Verify fecha_alta is auto-set"""
        response = client.post("/api/v1/vehicles", json=valid_vehicle_data)
        data = response.json()

        assert "fecha_alta" in data
        assert data["fecha_alta"] is not None

    def test_create_vehicle_with_missing_placa_returns_400(self, client, setup_database, valid_vehicle_data):
        """Verify 400 Bad Request when placa is missing"""
        invalid_data = valid_vehicle_data.copy()
        del invalid_data["placa"]

        response = client.post("/api/v1/vehicles", json=invalid_data)
        assert response.status_code == 400

    def test_create_vehicle_with_invalid_placa_returns_400(self, client, setup_database, valid_vehicle_data):
        """Verify 400 Bad Request when placa is invalid"""
        invalid_data = valid_vehicle_data.copy()
        invalid_data["placa"] = "INVALID"

        response = client.post("/api/v1/vehicles", json=invalid_data)
        assert response.status_code == 400

    def test_create_vehicle_with_invalid_anno_returns_400(self, client, setup_database, valid_vehicle_data):
        """Verify 400 Bad Request when anno is invalid"""
        invalid_data = valid_vehicle_data.copy()
        invalid_data["anno"] = 1989

        response = client.post("/api/v1/vehicles", json=invalid_data)
        assert response.status_code == 400

    def test_create_vehicle_with_invalid_tipo_vehiculo_returns_400(self, client, setup_database, valid_vehicle_data):
        """Verify 400 Bad Request when tipo_vehiculo is invalid"""
        invalid_data = valid_vehicle_data.copy()
        invalid_data["tipo_vehiculo"] = "INVALID_TYPE"

        response = client.post("/api/v1/vehicles", json=invalid_data)
        assert response.status_code == 400

    def test_create_vehicle_duplicate_placa_returns_400(self, client, setup_database, valid_vehicle_data):
        """Verify 400 Bad Request when placa is duplicate"""
        # Create first vehicle
        client.post("/api/v1/vehicles", json=valid_vehicle_data)

        # Try to create duplicate
        duplicate_data = valid_vehicle_data.copy()
        duplicate_data["numero_economico"] = "ECO-002"

        response = client.post("/api/v1/vehicles", json=duplicate_data)
        assert response.status_code == 400

    def test_create_vehicle_duplicate_numero_economico_returns_400(self, client, setup_database, valid_vehicle_data):
        """Verify 400 Bad Request when numero_economico is duplicate"""
        # Create first vehicle
        client.post("/api/v1/vehicles", json=valid_vehicle_data)

        # Try to create duplicate
        duplicate_data = valid_vehicle_data.copy()
        duplicate_data["placa"] = "XYZ789"

        response = client.post("/api/v1/vehicles", json=duplicate_data)
        assert response.status_code == 400

    def test_create_vehicle_validation_error_includes_field_details(self, client, setup_database, valid_vehicle_data):
        """Verify 400 response includes field-level error details"""
        invalid_data = valid_vehicle_data.copy()
        invalid_data["placa"] = "INVALID"

        response = client.post("/api/v1/vehicles", json=invalid_data)
        data = response.json()

        # Should have error details
        assert response.status_code == 400
        assert "detail" in data or "errors" in data

    def test_create_vehicle_multiple_validation_errors_returns_400(self, client, setup_database, valid_vehicle_data):
        """Verify 400 when multiple fields are invalid"""
        invalid_data = valid_vehicle_data.copy()
        invalid_data["placa"] = "INVALID"
        invalid_data["anno"] = 1989

        response = client.post("/api/v1/vehicles", json=invalid_data)
        assert response.status_code == 400

    def test_create_vehicle_returns_id_as_string(self, client, setup_database, valid_vehicle_data):
        """Verify returned ID is a string"""
        response = client.post("/api/v1/vehicles", json=valid_vehicle_data)
        data = response.json()

        assert isinstance(data["id"], str)
        assert len(data["id"]) > 0

    def test_create_vehicle_correct_field_values(self, client, setup_database, valid_vehicle_data):
        """Verify created vehicle has correct field values"""
        response = client.post("/api/v1/vehicles", json=valid_vehicle_data)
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

