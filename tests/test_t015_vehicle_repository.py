"""
T015: Vehicle Repository Layer Unit Tests
Tests the data access layer including CRUD operations, query validation,
and low-level database error handling.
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

from src.repositories.vehicle_repository import VehicleRepository
from src.utils.errors import ValidationError, NotFoundError, DatabaseError


class TestVehicleRepository:
    """Test suite for VehicleRepository data access layer"""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test environment before each test"""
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

    def _create_sample_vehicle(self, **overrides):
        """Helper to create a sample vehicle document"""
        # Use UUID portions for guaranteed uniqueness
        unique_id = uuid4().hex[:8]
        vehicle_data = {
            "id": uuid4().hex,
            "placa": "PLC" + unique_id.upper(),
            "numero_economico": "ECO" + unique_id.upper(),
            "marca": "Toyota",
            "modelo": "Hilux",
            "anno": 2020,
            "tipo_vehiculo": "RIGID_TRUCK",
            "capacidad_carga_kg": 1500,
            "peso_vacio_kg": 2500,
            "numero_serie": "SER" + str(uuid4().int % 100000).zfill(5),
            "poliza_seguro": "POL" + str(uuid4().int % 100000).zfill(5),
            "estado_vehiculo": "ACTIVE",
            "vigencia_seguro": "2030-12-31",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        vehicle_data.update(overrides)
        return vehicle_data

    # TEST SUITE: Create Operations
    def test_create_vehicle_with_explicit_id(self):
        """Test creating vehicle with explicit ID"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = vehicle_data["id"]
        
        self.repo.create(vehicle_data)
        
        found = self.repo.find_by_id(vehicle_id)
        assert found is not None
        assert found["id"] == vehicle_id

    def test_create_vehicle_returns_id(self):
        """Test that create returns the vehicle ID"""
        vehicle_data = self._create_sample_vehicle()
        
        result_id = self.repo.create(vehicle_data)
        
        assert result_id == vehicle_data["id"]

    def test_create_multiple_vehicles(self):
        """Test creating multiple vehicles"""
        ids = []
        for _ in range(3):
            vehicle_data = self._create_sample_vehicle()
            vehicle_id = self.repo.create(vehicle_data)
            ids.append(vehicle_id)
        
        for vehicle_id in ids:
            found = self.repo.find_by_id(vehicle_id)
            assert found is not None

    # TEST SUITE: Find by ID
    def test_find_by_id_retrieves_vehicle(self):
        """Test finding vehicle by ID"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        
        found = self.repo.find_by_id(vehicle_id)
        
        assert found is not None
        assert found["placa"] == vehicle_data["placa"]

    def test_find_by_id_raises_not_found(self):
        """Test that finding non-existent ID raises NotFoundError"""
        fake_id = uuid4().hex
        
        with pytest.raises(NotFoundError):
            self.repo.find_by_id(fake_id)

    def test_find_by_id_validates_uuid_format(self):
        """Test that invalid UUID format raises ValidationError"""
        with pytest.raises(ValidationError):
            self.repo.find_by_id("not_a_valid_uuid")

    def test_find_by_id_case_insensitive(self):
        """Test that ID search is case-insensitive"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        
        # Convert to uppercase and try to find
        found = self.repo.find_by_id(vehicle_id.upper())
        
        assert found is not None
        assert found["id"].lower() == vehicle_id.lower()

    # TEST SUITE: Find All (List)
    def test_find_all_returns_list(self):
        """Test find_all returns list of vehicles"""
        for _ in range(3):
            vehicle_data = self._create_sample_vehicle()
            self.repo.create(vehicle_data)
        
        vehicles, total = self.repo.find_all()
        
        assert isinstance(vehicles, list)
        assert len(vehicles) == 3
        assert total == 3

    def test_find_all_empty_collection(self):
        """Test find_all on empty collection"""
        vehicles, total = self.repo.find_all()
        
        assert vehicles == []
        assert total == 0

    def test_find_all_respects_limit(self):
        """Test find_all respects limit parameter"""
        for _ in range(5):
            vehicle_data = self._create_sample_vehicle()
            self.repo.create(vehicle_data)
        
        vehicles, total = self.repo.find_all(limit=2)
        
        assert len(vehicles) == 2
        assert total == 5

    def test_find_all_respects_offset(self):
        """Test find_all respects offset parameter"""
        ids = []
        for _ in range(5):
            vehicle_data = self._create_sample_vehicle()
            vehicle_id = self.repo.create(vehicle_data)
            ids.append(vehicle_id)
        
        vehicles1, _ = self.repo.find_all(limit=2, offset=0)
        vehicles2, _ = self.repo.find_all(limit=2, offset=2)
        
        # Verify different results
        assert vehicles1[0]["id"] != vehicles2[0]["id"]

    def test_find_all_pagination_consistency(self):
        """Test that pagination returns consistent results"""
        for _ in range(5):
            vehicle_data = self._create_sample_vehicle()
            self.repo.create(vehicle_data)
        
        # Get all in one query
        all_vehicles, total = self.repo.find_all(limit=10, offset=0)
        
        # Get in two batches
        batch1, _ = self.repo.find_all(limit=3, offset=0)
        batch2, _ = self.repo.find_all(limit=3, offset=3)
        
        combined = batch1 + batch2
        assert len(combined) == len(all_vehicles)

    # TEST SUITE: Update Operations
    def test_update_vehicle(self):
        """Test updating a vehicle"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        
        updated = self.repo.update(vehicle_id, {"estado_vehiculo": "MAINTENANCE"})
        
        assert updated["estado_vehiculo"] == "MAINTENANCE"

    def test_update_nonexistent_vehicle(self):
        """Test updating non-existent vehicle raises NotFoundError"""
        fake_id = uuid4().hex
        
        with pytest.raises(NotFoundError):
            self.repo.update(fake_id, {"estado_vehiculo": "INACTIVE"})

    def test_update_partial_fields(self):
        """Test that update only modifies specified fields"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        original_placa = vehicle_data["placa"]
        
        self.repo.update(vehicle_id, {"estado_vehiculo": "INACTIVE"})
        
        updated = self.repo.find_by_id(vehicle_id)
        assert updated["placa"] == original_placa
        assert updated["estado_vehiculo"] == "INACTIVE"

    def test_update_multiple_fields(self):
        """Test updating multiple fields at once"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        
        updated = self.repo.update(
            vehicle_id,
            {
                "estado_vehiculo": "MAINTENANCE",
                "capacidad_carga_kg": 2000,
                "peso_vacio_kg": 3000
            }
        )
        
        assert updated["estado_vehiculo"] == "MAINTENANCE"
        assert updated["capacidad_carga_kg"] == 2000
        assert updated["peso_vacio_kg"] == 3000

    # TEST SUITE: Delete Operations
    def test_delete_vehicle(self):
        """Test deleting a vehicle"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        
        success = self.repo.delete(vehicle_id)
        
        assert success is True

    def test_delete_nonexistent_vehicle(self):
        """Test deleting non-existent vehicle returns False"""
        fake_id = uuid4().hex
        
        result = self.repo.delete(fake_id)
        
        assert result is False

    def test_delete_makes_vehicle_unavailable(self):
        """Test that deleted vehicle cannot be found"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        
        self.repo.delete(vehicle_id)
        
        with pytest.raises(NotFoundError):
            self.repo.find_by_id(vehicle_id)

    # TEST SUITE: Find by Filter
    def test_find_by_status(self):
        """Test finding vehicles by status"""
        # Create vehicles with different statuses
        self.repo.create(self._create_sample_vehicle(estado_vehiculo="ACTIVE"))
        self.repo.create(self._create_sample_vehicle(estado_vehiculo="ACTIVE"))
        self.repo.create(self._create_sample_vehicle(estado_vehiculo="INACTIVE"))
        
        active_vehicles = self.repo.find_by_filter({"estado_vehiculo": "ACTIVE"})
        
        assert len(active_vehicles) == 2
        for v in active_vehicles:
            assert v["estado_vehiculo"] == "ACTIVE"

    def test_find_by_tipo_vehiculo(self):
        """Test finding vehicles by type"""
        self.repo.create(self._create_sample_vehicle(tipo_vehiculo="RIGID_TRUCK"))
        self.repo.create(self._create_sample_vehicle(tipo_vehiculo="TRACTOR_TRUCK"))
        self.repo.create(self._create_sample_vehicle(tipo_vehiculo="RIGID_TRUCK"))
        
        rigid_trucks = self.repo.find_by_filter({"tipo_vehiculo": "RIGID_TRUCK"})
        
        assert len(rigid_trucks) == 2

    def test_find_by_placa(self):
        """Test finding vehicle by license plate"""
        placa = "XYZ999"
        vehicle_data = self._create_sample_vehicle(placa=placa)
        self.repo.create(vehicle_data)
        
        found = self.repo.find_by_filter({"placa": placa})
        
        assert len(found) == 1
        assert found[0]["placa"] == placa

    # TEST SUITE: Index and Constraints
    def test_duplicate_placa_not_allowed(self):
        """Test that duplicate placa values are rejected"""
        placa = "DUP123"
        vehicle_data1 = self._create_sample_vehicle(placa=placa)
        vehicle_data2 = self._create_sample_vehicle(placa=placa)
        
        self.repo.create(vehicle_data1)
        
        with pytest.raises(Exception):  # DuplicateKeyError wrapped in DatabaseError
            self.repo.create(vehicle_data2)

    # TEST SUITE: Response Format
    def test_find_returns_document_dict(self):
        """Test that find returns proper document dict"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        
        found = self.repo.find_by_id(vehicle_id)
        
        assert isinstance(found, dict)
        assert "id" in found
        assert "placa" in found
        assert "created_at" in found

    def test_find_all_returns_list_of_dicts(self):
        """Test that find_all returns list of dicts"""
        for _ in range(2):
            vehicle_data = self._create_sample_vehicle()
            self.repo.create(vehicle_data)
        
        vehicles, _ = self.repo.find_all()
        
        assert isinstance(vehicles, list)
        assert all(isinstance(v, dict) for v in vehicles)
        assert all("id" in v for v in vehicles)

    # TEST SUITE: Edge Cases
    def test_create_and_immediately_find(self):
        """Test immediate retrieval after creation"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        
        found = self.repo.find_by_id(vehicle_id)
        
        assert found["id"] == vehicle_id
        assert found["placa"] == vehicle_data["placa"]

    def test_update_and_verify(self):
        """Test update followed by retrieval confirms changes"""
        vehicle_data = self._create_sample_vehicle()
        vehicle_id = self.repo.create(vehicle_data)
        
        new_status = "RETIRED"
        self.repo.update(vehicle_id, {"estado_vehiculo": new_status})
        
        retrieved = self.repo.find_by_id(vehicle_id)
        assert retrieved["estado_vehiculo"] == new_status

    def test_bulk_operations(self):
        """Test multiple CRUD operations in sequence"""
        # Create 5 vehicles
        ids = []
        for i in range(5):
            vehicle_data = self._create_sample_vehicle()
            vehicle_id = self.repo.create(vehicle_data)
            ids.append(vehicle_id)
        
        # Update all to MAINTENANCE
        for vehicle_id in ids:
            self.repo.update(vehicle_id, {"estado_vehiculo": "MAINTENANCE"})
        
        # Verify all updated
        for vehicle_id in ids:
            found = self.repo.find_by_id(vehicle_id)
            assert found["estado_vehiculo"] == "MAINTENANCE"
        
        # Delete 2
        self.repo.delete(ids[0])
        self.repo.delete(ids[1])
        
        # Verify 3 remain
        vehicles, total = self.repo.find_all()
        assert total == 3
