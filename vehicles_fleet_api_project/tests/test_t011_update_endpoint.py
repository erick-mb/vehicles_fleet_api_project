"""
RED PHASE: T011 - Implement PUT /api/v1/vehicles/{id} (Update Endpoint)

Failing tests based on T011 acceptance criteria.

Acceptance Criteria to verify:
- Endpoint accessible at PUT /api/v1/vehicles/{id}
- Accepts VehicleUpdateRequest JSON payload (partial updates allowed)
- Returns 200 OK with updated vehicle object
- Returns 404 Not Found if vehicle doesn't exist
- Returns 400 Bad Request for invalid ObjectId format
- Returns 400 if validation fails on any provided field
- Does not allow updating _id or fecha_alta
- Returns 400 if numero_economico or placa duplicated
- Response schema matches VehicleResponse
"""

import pytest
from bson import ObjectId
from fastapi.testclient import TestClient


class TestT011UpdateEndpoint:
    """Test suite for T011: PUT /api/v1/vehicles/{id} endpoint"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        from src.main import app
        return TestClient(app)

    @pytest.fixture
    def setup_vehicles(self):
        """Create test vehicles"""
        from src.services.vehicle_service import VehicleService
        from src.repositories.vehicle_repository import VehicleRepository
        from src.utils.database import DatabaseConnection

        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()

        repo = VehicleRepository()
        repo.vehicles_collection.delete_many({})

        service = VehicleService()

        vehicle1 = service.create_vehicle({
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
        })

        vehicle2 = service.create_vehicle({
            "placa": "XYZ789",
            "numero_economico": "ECO-002",
            "marca": "Kenworth",
            "modelo": "T680",
            "anno": 2020,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "capacidad_carga_kg": 25000.0,
            "numero_serie": "VIN-002",
            "estado_vehiculo": "ACTIVE",
            "poliza_seguro": "POL-002",
            "vigencia_seguro": "2026-06-30",
        })

        return vehicle1, vehicle2

    def test_endpoint_exists(self, client, setup_vehicles):
        """Verify PUT /api/v1/vehicles/{id} endpoint exists"""
        vehicle_id = setup_vehicles[0]["id"]
        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json={})
        assert response.status_code in [200, 400, 404, 500]  # Not 405 Method Not Allowed

    def test_update_vehicle_returns_200_ok(self, client, setup_vehicles):
        """Verify endpoint returns 200 OK on successful update"""
        vehicle_id = setup_vehicles[0]["id"]
        update_data = {"marca": "Volvo"}

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_data)
        assert response.status_code == 200

    def test_update_vehicle_returns_vehicle_object(self, client, setup_vehicles):
        """Verify endpoint returns updated vehicle object"""
        vehicle_id = setup_vehicles[0]["id"]
        update_data = {"marca": "Volvo"}

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_data)
        data = response.json()

        assert data["id"] == vehicle_id
        assert data["marca"] == "Volvo"

    def test_update_vehicle_preserves_unchanged_fields(self, client, setup_vehicles):
        """Verify unchanged fields are preserved"""
        vehicle_id = setup_vehicles[0]["id"]
        original = setup_vehicles[0]
        update_data = {"marca": "Volvo"}

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_data)
        data = response.json()

        assert data["placa"] == original["placa"]
        assert data["numero_economico"] == original["numero_economico"]
        assert data["anno"] == original["anno"]

    def test_update_vehicle_with_invalid_objectid_returns_400(self, client):
        """Verify 400 Bad Request for invalid ObjectId format"""
        response = client.put("/api/v1/vehicles/invalid-id-format", json={"marca": "Volvo"})
        assert response.status_code == 400

    def test_update_nonexistent_vehicle_returns_404(self, client):
        """Verify 404 Not Found when vehicle doesn't exist"""
        fake_id = str(ObjectId())
        response = client.put(f"/api/v1/vehicles/{fake_id}", json={"marca": "Volvo"})
        assert response.status_code == 404

    def test_update_vehicle_with_invalid_field_returns_400(self, client, setup_vehicles):
        """Verify 400 Bad Request on field validation failure"""
        vehicle_id = setup_vehicles[0]["id"]
        invalid_update = {"anno": 1989}  # Year before 1990

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=invalid_update)
        assert response.status_code == 400

    def test_update_vehicle_cannot_update_id(self, client, setup_vehicles):
        """Verify _id cannot be updated"""
        vehicle_id = setup_vehicles[0]["id"]
        fake_id = str(ObjectId())
        update_data = {"id": fake_id, "marca": "Volvo"}

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_data)
        data = response.json()

        # ID should remain unchanged
        assert data["id"] == vehicle_id

    def test_update_vehicle_cannot_update_fecha_alta(self, client, setup_vehicles):
        """Verify fecha_alta cannot be updated"""
        vehicle_id = setup_vehicles[0]["id"]
        
        # Get the current vehicle state via API to get stringified dates
        response = client.get(f"/api/v1/vehicles/{vehicle_id}")
        assert response.status_code == 200
        original_vehicle = response.json()
        original_fecha_alta = original_vehicle["fecha_alta"]

        from datetime import datetime
        new_fecha_alta = (datetime.utcnow()).isoformat() + "Z"
        
        update_data = {"fecha_alta": new_fecha_alta, "marca": "Volvo"}

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()

        # fecha_alta should remain unchanged (both will be strings in JSON)
        assert data["fecha_alta"] == original_fecha_alta
        # Mark should have been updated
        assert data["marca"] == "Volvo"

    def test_update_vehicle_duplicate_placa_returns_400(self, client, setup_vehicles):
        """Verify 400 Bad Request when placa is duplicated"""
        vehicle1_id = setup_vehicles[0]["id"]
        vehicle2_placa = setup_vehicles[1]["placa"]

        update_data = {"placa": vehicle2_placa}

        response = client.put(f"/api/v1/vehicles/{vehicle1_id}", json=update_data)
        assert response.status_code == 400

    def test_update_vehicle_duplicate_numero_economico_returns_400(self, client, setup_vehicles):
        """Verify 400 Bad Request when numero_economico is duplicated"""
        vehicle1_id = setup_vehicles[0]["id"]
        vehicle2_numero = setup_vehicles[1]["numero_economico"]

        update_data = {"numero_economico": vehicle2_numero}

        response = client.put(f"/api/v1/vehicles/{vehicle1_id}", json=update_data)
        assert response.status_code == 400

    def test_update_vehicle_partial_update_allowed(self, client, setup_vehicles):
        """Verify partial updates are allowed (only update marca)"""
        vehicle_id = setup_vehicles[0]["id"]
        update_data = {"marca": "NewBrand"}

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["marca"] == "NewBrand"

    def test_update_vehicle_multiple_fields(self, client, setup_vehicles):
        """Verify multiple fields can be updated at once"""
        vehicle_id = setup_vehicles[0]["id"]
        update_data = {
            "marca": "Volvo",
            "modelo": "FH16",
            "estado_vehiculo": "IN_MAINTENANCE"
        }

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()

        assert data["marca"] == "Volvo"
        assert data["modelo"] == "FH16"
        assert data["estado_vehiculo"] == "IN_MAINTENANCE"

    def test_update_vehicle_response_schema(self, client, setup_vehicles):
        """Verify response matches VehicleResponse schema"""
        vehicle_id = setup_vehicles[0]["id"]
        update_data = {"marca": "Volvo"}

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_data)
        data = response.json()

        required_fields = [
            "id", "placa", "numero_economico", "marca", "modelo",
            "anno", "tipo_vehiculo", "capacidad_carga_kg", "numero_serie",
            "estado_vehiculo", "poliza_seguro", "vigencia_seguro"
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"

    def test_update_vehicle_empty_payload_is_valid(self, client, setup_vehicles):
        """Verify empty update payload (no changes) returns 200"""
        vehicle_id = setup_vehicles[0]["id"]
        update_data = {}

        response = client.put(f"/api/v1/vehicles/{vehicle_id}", json=update_data)
        # Empty update should be allowed (no fields to change)
        assert response.status_code in [200, 400]  # Either 200 (no-op) or 400 (empty not allowed)

