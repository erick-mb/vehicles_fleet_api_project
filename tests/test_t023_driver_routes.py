"""T023: Driver Routes and Endpoints Tests"""

import pytest
from datetime import datetime
from uuid import uuid4
from fastapi.testclient import TestClient

from src.main import app
from src.repositories.driver_repository import DriverRepository
from src.models.schemas import DriverStatus
from src.utils.database import DatabaseConnection


class TestDriverListEndpoint:
    """Test suite for GET /api/v1/drivers endpoint"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        repo = DriverRepository()
        repo.drivers_collection.delete_many({})
        
        yield
        
        repo.drivers_collection.delete_many({})

    def test_list_drivers_returns_200(self, client):
        """Test that GET /api/v1/drivers returns 200"""
        response = client.get("/api/v1/drivers")
        assert response.status_code == 200

    def test_list_drivers_response_format(self, client):
        """Test that list response has correct format."""
        response = client.get("/api/v1/drivers")
        assert response.status_code == 200
        
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "limit" in data
        assert "offset" in data

    def test_list_drivers_empty_initially(self, client):
        """Test that list is empty initially."""
        response = client.get("/api/v1/drivers")
        data = response.json()
        
        assert data["total"] == 0
        assert data["items"] == []

    def test_list_drivers_with_pagination(self, client):
        """Test that pagination works correctly."""
        repo = DriverRepository()
        
        # Create 10 drivers
        for i in range(10):
            repo.drivers_collection.insert_one({
                "id": uuid4().hex,
                "name": f"Driver {i}",
                "license_number": f"DL{i:08d}",
                "phone": f"{i}{i}{i:08d}",
                "license_expiration_date": "2026-12-31",
                "status": "inactive",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            })
        
        # Get first page
        response = client.get("/api/v1/drivers?limit=5&offset=0")
        data = response.json()
        
        assert data["total"] == 10
        assert len(data["items"]) == 5
        assert data["limit"] == 5
        assert data["offset"] == 0

    def test_list_drivers_respects_offset(self, client):
        """Test that offset parameter works."""
        repo = DriverRepository()
        
        # Create drivers
        for i in range(10):
            repo.drivers_collection.insert_one({
                "id": uuid4().hex,
                "name": f"Driver {i}",
                "license_number": f"DL{i:08d}",
                "phone": f"{i}{i}{i:08d}",
                "license_expiration_date": "2026-12-31",
                "status": "inactive",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            })
        
        # Get second page
        response = client.get("/api/v1/drivers?limit=3&offset=3")
        data = response.json()
        
        assert len(data["items"]) == 3
        assert data["offset"] == 3


class TestDriverCreateEndpoint:
    """Test suite for POST /api/v1/drivers endpoint"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        repo = DriverRepository()
        repo.drivers_collection.delete_many({})
        
        yield
        
        repo.drivers_collection.delete_many({})

    def test_create_driver_returns_201(self, client):
        """Test that POST /api/v1/drivers returns 201."""
        payload = {
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "email": "john@example.com"
        }
        
        response = client.post("/api/v1/drivers", json=payload)
        assert response.status_code == 201

    def test_create_driver_response_includes_id(self, client):
        """Test that response includes driver ID."""
        payload = {
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31"
        }
        
        response = client.post("/api/v1/drivers", json=payload)
        data = response.json()
        
        assert "id" in data
        assert data["id"] is not None
        assert len(data["id"]) == 32  # UUID hex format

    def test_create_driver_validation_error_missing_field(self, client):
        """Test that missing required field returns 400."""
        payload = {
            "name": "John Doe",
            "license_number": "DL12345678"
            # missing phone and license_expiration_date
        }
        
        response = client.post("/api/v1/drivers", json=payload)
        assert response.status_code == 400

    def test_create_driver_validation_error_invalid_phone(self, client):
        """Test that invalid phone format returns 400."""
        payload = {
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "123",  # too short
            "license_expiration_date": "2026-12-31"
        }
        
        response = client.post("/api/v1/drivers", json=payload)
        assert response.status_code == 400

    def test_create_driver_duplicate_license_returns_409(self, client):
        """Test that duplicate license number returns 409."""
        repo = DriverRepository()
        
        # Create first driver
        repo.drivers_collection.insert_one({
            "id": uuid4().hex,
            "name": "Driver One",
            "license_number": "DL12345678",
            "phone": "1111111111",
            "license_expiration_date": "2026-12-31",            "status": "inactive",            "status": "inactive",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        # Try to create with same license
        payload = {
            "name": "Driver Two",
            "license_number": "DL12345678",
            "phone": "2222222222",
            "license_expiration_date": "2026-12-31"
        }
        
        response = client.post("/api/v1/drivers", json=payload)
        assert response.status_code == 409

    def test_create_driver_auto_uppercases_license(self, client):
        """Test that license number is auto-uppercased."""
        payload = {
            "name": "John Doe",
            "license_number": "dl12345678",  # lowercase
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31"
        }
        
        response = client.post("/api/v1/drivers", json=payload)
        data = response.json()
        
        assert response.status_code == 201
        assert data["license_number"] == "DL12345678"


class TestDriverRetrieveEndpoint:
    """Test suite for GET /api/v1/drivers/{id} endpoint"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        repo = DriverRepository()
        repo.drivers_collection.delete_many({})
        
        yield
        
        repo.drivers_collection.delete_many({})

    def test_retrieve_driver_returns_200(self, client):
        """Test that GET /api/v1/drivers/{id} returns 200."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "status": "inactive",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        response = client.get(f"/api/v1/drivers/{driver_id}")
        assert response.status_code == 200

    def test_retrieve_driver_response_includes_all_fields(self, client):
        """Test that response includes all driver fields."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "email": "john@example.com",
            "status": DriverStatus.ACTIVE,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        response = client.get(f"/api/v1/drivers/{driver_id}")
        data = response.json()
        
        assert data["id"] == driver_id
        assert data["name"] == "John Doe"
        assert data["license_number"] == "DL12345678"
        assert data["phone"] == "1234567890"
        assert data["email"] == "john@example.com"

    def test_retrieve_nonexistent_driver_returns_404(self, client):
        """Test that retrieving nonexistent driver returns 404."""
        fake_id = uuid4().hex
        response = client.get(f"/api/v1/drivers/{fake_id}")
        assert response.status_code == 404

    def test_retrieve_invalid_id_returns_400(self, client):
        """Test that invalid ID format returns 400."""
        response = client.get("/api/v1/drivers/invalid_id")
        assert response.status_code == 400


class TestDriverUpdateEndpoint:
    """Test suite for PUT /api/v1/drivers/{id} endpoint"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        repo = DriverRepository()
        repo.drivers_collection.delete_many({})
        
        yield
        
        repo.drivers_collection.delete_many({})

    def test_update_driver_returns_200(self, client):
        """Test that PUT /api/v1/drivers/{id} returns 200."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "status": DriverStatus.INACTIVE,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        payload = {"status": "active"}
        response = client.put(f"/api/v1/drivers/{driver_id}", json=payload)
        assert response.status_code == 200

    def test_update_driver_partial_update(self, client):
        """Test that partial update works."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "status": "inactive",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        payload = {"name": "Jane Doe"}
        response = client.put(f"/api/v1/drivers/{driver_id}", json=payload)
        data = response.json()
        
        assert response.status_code == 200
        assert data["name"] == "Jane Doe"
        assert data["license_number"] == "DL12345678"  # unchanged

    def test_update_nonexistent_driver_returns_404(self, client):
        """Test that updating nonexistent driver returns 404."""
        fake_id = uuid4().hex
        payload = {"name": "New Name"}
        
        response = client.put(f"/api/v1/drivers/{fake_id}", json=payload)
        assert response.status_code == 404

    def test_update_invalid_id_returns_400(self, client):
        """Test that invalid ID format returns 400."""
        payload = {"name": "New Name"}
        response = client.put("/api/v1/drivers/invalid_id", json=payload)
        assert response.status_code == 400

    def test_update_duplicate_license_returns_409(self, client):
        """Test that duplicate license on update returns 409."""
        repo = DriverRepository()
        
        # Create two drivers
        driver1_id = uuid4().hex
        driver2_id = uuid4().hex
        
        repo.drivers_collection.insert_one({
            "id": driver1_id,
            "name": "Driver One",
            "license_number": "DL11111111",
            "phone": "1111111111",
            "license_expiration_date": "2026-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        repo.drivers_collection.insert_one({
            "id": driver2_id,
            "name": "Driver Two",
            "license_number": "DL22222222",
            "phone": "2222222222",
            "license_expiration_date": "2026-12-31",            "status": "inactive",            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        # Try to change driver1's license to driver2's license
        payload = {"license_number": "DL22222222"}
        response = client.put(f"/api/v1/drivers/{driver1_id}", json=payload)
        assert response.status_code == 409


class TestDriverDeleteEndpoint:
    """Test suite for DELETE /api/v1/drivers/{id} endpoint"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        if not DatabaseConnection.is_connected():
            DatabaseConnection.connect()
        
        repo = DriverRepository()
        repo.drivers_collection.delete_many({})
        
        yield
        
        repo.drivers_collection.delete_many({})

    def test_delete_driver_returns_204(self, client):
        """Test that DELETE /api/v1/drivers/{id} returns 204."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        response = client.delete(f"/api/v1/drivers/{driver_id}")
        assert response.status_code == 204

    def test_delete_driver_is_permanent(self, client):
        """Test that delete is permanent."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        # Delete driver
        response = client.delete(f"/api/v1/drivers/{driver_id}")
        assert response.status_code == 204
        
        # Try to retrieve deleted driver
        response = client.get(f"/api/v1/drivers/{driver_id}")
        assert response.status_code == 404

    def test_delete_nonexistent_driver_returns_404(self, client):
        """Test that deleting nonexistent driver returns 404."""
        fake_id = uuid4().hex
        response = client.delete(f"/api/v1/drivers/{fake_id}")
        assert response.status_code == 404

    def test_delete_invalid_id_returns_400(self, client):
        """Test that invalid ID format returns 400."""
        response = client.delete("/api/v1/drivers/invalid_id")
        assert response.status_code == 400

    def test_delete_response_no_body(self, client):
        """Test that delete response has no body."""
        repo = DriverRepository()
        
        driver_id = uuid4().hex
        repo.drivers_collection.insert_one({
            "id": driver_id,
            "name": "John Doe",
            "license_number": "DL12345678",
            "phone": "1234567890",
            "license_expiration_date": "2026-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        response = client.delete(f"/api/v1/drivers/{driver_id}")
        
        assert response.status_code == 204
        assert len(response.content) == 0
