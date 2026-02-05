"""
T012: DELETE /api/v1/vehicles/{id} endpoint tests
Tests the delete endpoint for removing vehicles from the system.
"""

import pytest
import os

# Set test environment BEFORE any imports
os.environ["MONGODB_URL"] = os.getenv("MONGODB_TEST_URL", "mongodb://localhost:27017/vehicles_test")

# Reload config module to pick up test environment
import importlib
import sys
if 'src.config' in sys.modules:
    importlib.reload(sys.modules['src.config'])
if 'src.main' in sys.modules:
    importlib.reload(sys.modules['src.main'])

from fastapi.testclient import TestClient
from bson import ObjectId

from src.main import app
from src.services.vehicle_service import VehicleService
from src.repositories.vehicle_repository import VehicleRepository
from src.utils.database import DatabaseConnection


# Fixtures
@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)


@pytest.fixture
def sample_vehicle_id():
    """Create a sample vehicle and return its ID."""
    if not DatabaseConnection.is_connected():
        DatabaseConnection.connect()
    
    repo = VehicleRepository()
    repo.vehicles_collection.delete_many({})
    
    # Insert directly to avoid service layer validation complexity
    from datetime import datetime
    vehicle_doc = {
        "placa": "TST0001",
        "numero_economico": "E0001",
        "marca": "Test",
        "modelo": "Model",
        "anno": 2023,
        "tipo_vehiculo": "TRACTOR_TRUCK",
        "estado_vehiculo": "ACTIVE",
        "capacidad_carga_kg": 1000.0,
        "numero_serie": "SN001",
        "poliza_seguro": "POL001",
        "vigencia_seguro": "2025-12-31",
        "fecha_alta": datetime.utcnow()
    }
    
    result = repo.vehicles_collection.insert_one(vehicle_doc)
    return str(result.inserted_id)


class TestDeleteEndpoint:
    """Test suite for DELETE /api/v1/vehicles/{id}"""
    
    def test_delete_existing_vehicle_returns_204(self, client, sample_vehicle_id):
        """Test successful deletion returns 204 No Content."""
        response = client.delete(f"/api/v1/vehicles/{sample_vehicle_id}")
        assert response.status_code == 204
        # Verify body is empty
        assert response.content == b""
    
    def test_delete_nonexistent_vehicle_returns_404(self, client):
        """Test deleting non-existent vehicle returns 404."""
        fake_id = str(ObjectId())
        response = client.delete(f"/api/v1/vehicles/{fake_id}")
        assert response.status_code == 404
        assert "error_code" in response.json()
        assert response.json()["error_code"] == "NOT_FOUND"
    
    def test_delete_invalid_objectid_returns_400(self, client):
        """Test deleting with invalid ObjectId format returns 400."""
        response = client.delete("/api/v1/vehicles/invalid_id")
        assert response.status_code == 400
        assert "error_code" in response.json()
        assert response.json()["error_code"] == "VALIDATION_ERROR"
    
    def test_delete_vehicle_is_permanent(self, client, sample_vehicle_id):
        """Test that deletion is permanent - vehicle cannot be retrieved after delete."""
        # Delete the vehicle
        delete_response = client.delete(f"/api/v1/vehicles/{sample_vehicle_id}")
        assert delete_response.status_code == 204
        
        # Try to retrieve the deleted vehicle
        get_response = client.get(f"/api/v1/vehicles/{sample_vehicle_id}")
        assert get_response.status_code == 404
    
    def test_delete_response_no_body(self, client, sample_vehicle_id):
        """Test that 204 response has no body content."""
        response = client.delete(f"/api/v1/vehicles/{sample_vehicle_id}")
        assert response.status_code == 204
        assert response.text == ""
        assert len(response.content) == 0
    
    def test_delete_multiple_vehicles(self, client):
        """Test deleting multiple different vehicles."""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        from datetime import datetime
        repo = VehicleRepository()
        
        # Create two vehicles
        v1_id = str(repo.vehicles_collection.insert_one({
            "placa": "TST0002",
            "numero_economico": "E0002",
            "marca": "Test",
            "modelo": "Model",
            "anno": 2023,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "estado_vehiculo": "ACTIVE",
            "capacidad_carga_kg": 1000.0,
            "numero_serie": "SN002",
            "poliza_seguro": "POL002",
            "vigencia_seguro": "2025-12-31",
            "fecha_alta": datetime.utcnow()
        }).inserted_id)
        
        v2_id = str(repo.vehicles_collection.insert_one({
            "placa": "TST0003",
            "numero_economico": "E0003",
            "marca": "Test",
            "modelo": "Model",
            "anno": 2023,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "estado_vehiculo": "ACTIVE",
            "capacidad_carga_kg": 1000.0,
            "numero_serie": "SN003",
            "poliza_seguro": "POL003",
            "vigencia_seguro": "2025-12-31",
            "fecha_alta": datetime.utcnow()
        }).inserted_id)
        
        # Delete first vehicle
        response1 = client.delete(f"/api/v1/vehicles/{v1_id}")
        assert response1.status_code == 204
        
        # Delete second vehicle
        response2 = client.delete(f"/api/v1/vehicles/{v2_id}")
        assert response2.status_code == 204
        
        # Verify both are gone
        assert client.get(f"/api/v1/vehicles/{v1_id}").status_code == 404
        assert client.get(f"/api/v1/vehicles/{v2_id}").status_code == 404
    
    def test_delete_already_deleted_vehicle_returns_404(self, client, sample_vehicle_id):
        """Test deleting an already deleted vehicle returns 404."""
        # Delete once
        response1 = client.delete(f"/api/v1/vehicles/{sample_vehicle_id}")
        assert response1.status_code == 204
        
        # Try to delete again
        response2 = client.delete(f"/api/v1/vehicles/{sample_vehicle_id}")
        assert response2.status_code == 404
    
    def test_delete_with_uppercase_hex_id(self, client):
        """Test deleting with uppercase hex ObjectId."""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        from datetime import datetime
        repo = VehicleRepository()
        
        vehicle_doc = {
            "placa": "TST0004",
            "numero_economico": "E0004",
            "marca": "Test",
            "modelo": "Model",
            "anno": 2023,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "estado_vehiculo": "ACTIVE",
            "capacidad_carga_kg": 1000.0,
            "numero_serie": "SN004",
            "poliza_seguro": "POL004",
            "vigencia_seguro": "2025-12-31",
            "fecha_alta": datetime.utcnow()
        }
        
        result = repo.vehicles_collection.insert_one(vehicle_doc)
        
        # Use uppercase ID
        vehicle_id_upper = str(result.inserted_id).upper()
        response = client.delete(f"/api/v1/vehicles/{vehicle_id_upper}")
        
        # Should still work (ObjectId is case-insensitive hex)
        assert response.status_code == 204
    
    def test_delete_with_special_characters_in_id_returns_400(self, client):
        """Test that special characters in ID return 400."""
        response = client.delete("/api/v1/vehicles/special!@#$")
        assert response.status_code == 400
        assert response.json()["error_code"] == "VALIDATION_ERROR"
    
    def test_delete_empty_id_returns_404_or_400(self, client):
        """Test that empty ID returns error."""
        response = client.delete("/api/v1/vehicles/")
        # FastAPI routes /api/v1/vehicles/ to list endpoint, so this should be 404 or different
        # Actual behavior depends on routing
        assert response.status_code in [404, 405]
    
    def test_delete_response_headers(self, client, sample_vehicle_id):
        """Test that response includes proper headers."""
        response = client.delete(f"/api/v1/vehicles/{sample_vehicle_id}")
        assert response.status_code == 204
        assert "content-type" in response.headers or len(response.content) == 0
    
    def test_delete_preserves_other_vehicles(self, client):
        """Test that deleting one vehicle doesn't affect others."""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        from datetime import datetime
        repo = VehicleRepository()
        
        # Create two vehicles
        v1 = repo.vehicles_collection.insert_one({
            "placa": "TST0005",
            "numero_economico": "E0005",
            "marca": "Test",
            "modelo": "Model",
            "anno": 2023,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "estado_vehiculo": "ACTIVE",
            "capacidad_carga_kg": 1000.0,
            "numero_serie": "SN005",
            "poliza_seguro": "POL005",
            "vigencia_seguro": "2025-12-31",
            "fecha_alta": datetime.utcnow()
        })
        
        v2 = repo.vehicles_collection.insert_one({
            "placa": "TST0006",
            "numero_economico": "E0006",
            "marca": "Test",
            "modelo": "Model",
            "anno": 2023,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "estado_vehiculo": "ACTIVE",
            "capacidad_carga_kg": 1000.0,
            "numero_serie": "SN006",
            "poliza_seguro": "POL006",
            "vigencia_seguro": "2025-12-31",
            "fecha_alta": datetime.utcnow()
        })
        
        v1_id = str(v1.inserted_id)
        v2_id = str(v2.inserted_id)
        
        # Delete v1
        response = client.delete(f"/api/v1/vehicles/{v1_id}")
        assert response.status_code == 204
        
        # Verify v2 still exists
        v2_response = client.get(f"/api/v1/vehicles/{v2_id}")
        assert v2_response.status_code == 200
        assert v2_response.json()["placa"] == "TST0006"
