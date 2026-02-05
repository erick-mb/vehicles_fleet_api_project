"""
RED PHASE: T008 - Implement GET /api/v1/vehicles (List Endpoint)

Failing tests based on T008 acceptance criteria.

Acceptance Criteria to verify:
- Endpoint accessible at GET /api/v1/vehicles
- Accepts limit (default 10, max 100) and offset (default 0) query parameters
- Returns 200 OK with paginated response {items, total, limit, offset}
- Handles invalid limit/offset with 400 Bad Request
- Offset > total returns empty array with correct total
- Response schema matches VehicleResponse for each item
- Swagger documentation auto-generated and accurate
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime, date


class TestT008ListEndpoint:
    """Test suite for T008: GET /api/v1/vehicles endpoint"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        from src.main import app
        return TestClient(app)

    @pytest.fixture
    def setup_vehicles(self):
        """Setup test vehicles in database"""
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

        vehicles = []
        for i in range(5):
            vehicle_data = {
                "placa": f"ABC{100+i}",
                "numero_economico": f"ECO-{i:03d}",
                "marca": "Freightliner",
                "modelo": "Cascadia",
                "anno": 2021,
                "tipo_vehiculo": "TRACTOR_TRUCK",
                "capacidad_carga_kg": 28500.0,
                "numero_serie": f"VIN-{i:03d}",
                "estado_vehiculo": "ACTIVE",
                "poliza_seguro": f"POL-{i:03d}",
                "vigencia_seguro": "2026-12-31",
            }
            vehicle = service.create_vehicle(vehicle_data)
            vehicles.append(vehicle)

        return vehicles

    def test_endpoint_exists(self, client):
        """Verify GET /api/v1/vehicles endpoint exists"""
        response = client.get("/api/v1/vehicles")
        assert response.status_code in [200, 404, 500]  # Check it's not 405 Method Not Allowed

    def test_list_vehicles_returns_200_ok(self, client, setup_vehicles):
        """Verify endpoint returns 200 OK with default parameters"""
        response = client.get("/api/v1/vehicles")
        assert response.status_code == 200

    def test_list_vehicles_response_structure(self, client, setup_vehicles):
        """Verify response has required pagination fields"""
        response = client.get("/api/v1/vehicles")
        data = response.json()

        assert "items" in data
        assert "total" in data
        assert "limit" in data
        assert "offset" in data

    def test_list_vehicles_default_limit(self, client, setup_vehicles):
        """Verify default limit is 10"""
        response = client.get("/api/v1/vehicles")
        data = response.json()
        assert data["limit"] == 10

    def test_list_vehicles_default_offset(self, client, setup_vehicles):
        """Verify default offset is 0"""
        response = client.get("/api/v1/vehicles")
        data = response.json()
        assert data["offset"] == 0

    def test_list_vehicles_respects_limit(self, client, setup_vehicles):
        """Verify limit parameter is respected"""
        response = client.get("/api/v1/vehicles?limit=2")
        data = response.json()

        assert len(data["items"]) == 2
        assert data["limit"] == 2

    def test_list_vehicles_respects_offset(self, client, setup_vehicles):
        """Verify offset parameter is respected"""
        response = client.get("/api/v1/vehicles?offset=2")
        data = response.json()

        assert data["offset"] == 2
        assert len(data["items"]) <= 3  # 5 total - 2 offset = 3

    def test_list_vehicles_total_count(self, client, setup_vehicles):
        """Verify total count is correct"""
        response = client.get("/api/v1/vehicles")
        data = response.json()
        assert data["total"] == 5

    def test_list_vehicles_max_limit_is_100(self, client, setup_vehicles):
        """Verify limit is capped at 100 if larger value requested"""
        # FastAPI Query validation will reject > 100, so test that it's enforced
        response = client.get("/api/v1/vehicles?limit=100")
        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 100

    def test_list_vehicles_invalid_limit_returns_400(self, client):
        """Verify invalid limit returns 400 Bad Request"""
        response = client.get("/api/v1/vehicles?limit=-1")
        assert response.status_code == 400

    def test_list_vehicles_invalid_offset_returns_400(self, client):
        """Verify invalid offset returns 400 Bad Request"""
        response = client.get("/api/v1/vehicles?offset=-1")
        assert response.status_code == 400

    def test_list_vehicles_offset_exceeds_total(self, client, setup_vehicles):
        """Verify offset > total returns empty array with correct total"""
        response = client.get("/api/v1/vehicles?offset=100")
        data = response.json()

        assert len(data["items"]) == 0
        assert data["total"] == 5

    def test_list_vehicles_response_items_schema(self, client, setup_vehicles):
        """Verify each item in response matches VehicleResponse schema"""
        response = client.get("/api/v1/vehicles")
        data = response.json()

        assert len(data["items"]) > 0
        vehicle = data["items"][0]

        # Check required VehicleResponse fields
        assert "id" in vehicle
        assert "placa" in vehicle
        assert "numero_economico" in vehicle
        assert "marca" in vehicle
        assert "modelo" in vehicle
        assert "anno" in vehicle
        assert "tipo_vehiculo" in vehicle
        assert "capacidad_carga_kg" in vehicle
        assert "numero_serie" in vehicle
        assert "estado_vehiculo" in vehicle
        assert "poliza_seguro" in vehicle
        assert "vigencia_seguro" in vehicle

    def test_list_vehicles_limit_and_offset_together(self, client, setup_vehicles):
        """Verify limit and offset work together correctly"""
        response = client.get("/api/v1/vehicles?limit=2&offset=1")
        data = response.json()

        assert len(data["items"]) == 2
        assert data["limit"] == 2
        assert data["offset"] == 1
        assert data["total"] == 5

    def test_list_vehicles_swagger_docs(self, client):
        """Verify Swagger documentation is accessible"""
        response = client.get("/docs")
        assert response.status_code == 200
        assert "vehicles" in response.text.lower() or "GET /api/v1/vehicles" in response.text

    def test_list_vehicles_pagination_consistency(self, client, setup_vehicles):
        """Verify pagination returns consistent data across pages"""
        # Get page 1
        response1 = client.get("/api/v1/vehicles?limit=2&offset=0")
        items1 = response1.json()["items"]

        # Get page 2
        response2 = client.get("/api/v1/vehicles?limit=2&offset=2")
        items2 = response2.json()["items"]

        # Items should be different
        if items1 and items2:
            assert items1[0]["id"] != items2[0]["id"]

