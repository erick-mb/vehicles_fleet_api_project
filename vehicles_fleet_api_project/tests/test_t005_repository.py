"""
RED PHASE: T005 - Implement Vehicle Repository Layer

Failing tests based on T005 acceptance criteria.

Acceptance Criteria to verify:
- create(document) inserts vehicle and returns inserted_id
- find_by_id(id) returns single vehicle or raises NotFoundError
- find_all(limit, offset) returns paginated list with total count
- update(id, data) updates fields and returns updated document
- delete(id) removes document and returns True/False
- Unique indexes on placa and numero_economico enforced
- All queries handle MongoDB ObjectId conversion properly
"""

import pytest
from bson import ObjectId


class TestT005VehicleRepository:
    """Test suite for T005: Vehicle Repository Layer"""

    @pytest.fixture
    def repository(self):
        """Create a repository instance for testing"""
        from src.repositories.vehicle_repository import VehicleRepository
        
        repo = VehicleRepository()
        # Clear collection before each test
        repo.vehicles_collection.delete_many({})
        return repo

    @pytest.fixture
    def sample_vehicle(self):
        """Sample vehicle document for testing"""
        return {
            "placa": "ABC123",
            "numero_economico": "ECO-001",
            "marca": "Freightliner",
            "modelo": "Cascadia",
            "anno": 2021,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "capacidad_carga_kg": 28500.0,
            "numero_serie": "VIN123456",
            "estado_vehiculo": "ACTIVE",
            "poliza_seguro": "POL-001",
            "vigencia_seguro": "2026-12-31",
        }

    def test_repository_has_vehicles_collection(self, repository):
        """Verify repository has vehicles_collection attribute"""
        assert hasattr(repository, "vehicles_collection")
        assert repository.vehicles_collection is not None

    def test_create_inserts_document_and_returns_id(self, repository, sample_vehicle):
        """Verify create() inserts vehicle and returns inserted_id"""
        inserted_id = repository.create(sample_vehicle)
        
        assert inserted_id is not None
        assert isinstance(inserted_id, ObjectId)
        
        # Verify document was inserted
        found = repository.vehicles_collection.find_one({"_id": inserted_id})
        assert found is not None
        assert found["placa"] == "ABC123"

    def test_find_by_id_returns_vehicle(self, repository, sample_vehicle):
        """Verify find_by_id() returns vehicle document"""
        inserted_id = repository.create(sample_vehicle)
        
        vehicle = repository.find_by_id(inserted_id)
        assert vehicle is not None
        assert vehicle["placa"] == "ABC123"

    def test_find_by_id_raises_not_found_error(self, repository):
        """Verify find_by_id() raises NotFoundError for non-existent ID"""
        from src.utils.errors import NotFoundError
        
        fake_id = ObjectId()
        with pytest.raises(NotFoundError):
            repository.find_by_id(fake_id)

    def test_find_by_id_with_string_id(self, repository, sample_vehicle):
        """Verify find_by_id() handles string ObjectId conversion"""
        inserted_id = repository.create(sample_vehicle)
        
        # Pass ObjectId as string
        vehicle = repository.find_by_id(str(inserted_id))
        assert vehicle is not None
        assert vehicle["placa"] == "ABC123"

    def test_find_all_returns_paginated_list(self, repository, sample_vehicle):
        """Verify find_all() returns list with total count"""
        # Insert 3 vehicles
        for i in range(3):
            vehicle = sample_vehicle.copy()
            vehicle["placa"] = f"ABC{100+i}"
            vehicle["numero_economico"] = f"ECO-{i:03d}"
            repository.create(vehicle)
        
        vehicles, total = repository.find_all(limit=10, offset=0)
        assert len(vehicles) == 3
        assert total == 3

    def test_find_all_respects_limit(self, repository, sample_vehicle):
        """Verify find_all() respects limit parameter"""
        for i in range(5):
            vehicle = sample_vehicle.copy()
            vehicle["placa"] = f"ABC{100+i}"
            vehicle["numero_economico"] = f"ECO-{i:03d}"
            repository.create(vehicle)
        
        vehicles, total = repository.find_all(limit=2, offset=0)
        assert len(vehicles) == 2
        assert total == 5

    def test_find_all_respects_offset(self, repository, sample_vehicle):
        """Verify find_all() respects offset parameter"""
        for i in range(5):
            vehicle = sample_vehicle.copy()
            vehicle["placa"] = f"ABC{100+i}"
            vehicle["numero_economico"] = f"ECO-{i:03d}"
            repository.create(vehicle)
        
        vehicles, total = repository.find_all(limit=10, offset=2)
        assert len(vehicles) == 3
        assert total == 5

    def test_update_modifies_document(self, repository, sample_vehicle):
        """Verify update() modifies document and returns updated version"""
        inserted_id = repository.create(sample_vehicle)
        
        update_data = {"marca": "Volvo", "modelo": "FH16"}
        updated = repository.update(inserted_id, update_data)
        
        assert updated is not None
        assert updated["marca"] == "Volvo"
        assert updated["modelo"] == "FH16"
        assert updated["placa"] == "ABC123"  # unchanged field

    def test_update_with_string_id(self, repository, sample_vehicle):
        """Verify update() handles string ObjectId conversion"""
        inserted_id = repository.create(sample_vehicle)
        
        update_data = {"marca": "Volvo"}
        updated = repository.update(str(inserted_id), update_data)
        
        assert updated is not None
        assert updated["marca"] == "Volvo"

    def test_delete_removes_document(self, repository, sample_vehicle):
        """Verify delete() removes document and returns True"""
        inserted_id = repository.create(sample_vehicle)
        
        result = repository.delete(inserted_id)
        assert result is True
        
        # Verify document was deleted
        found = repository.vehicles_collection.find_one({"_id": inserted_id})
        assert found is None

    def test_delete_nonexistent_returns_false(self, repository):
        """Verify delete() returns False for non-existent document"""
        fake_id = ObjectId()
        result = repository.delete(fake_id)
        assert result is False

    def test_delete_with_string_id(self, repository, sample_vehicle):
        """Verify delete() handles string ObjectId conversion"""
        inserted_id = repository.create(sample_vehicle)
        
        result = repository.delete(str(inserted_id))
        assert result is True

    def test_placa_unique_index_enforced(self, repository, sample_vehicle):
        """Verify unique index on placa is enforced"""
        from pymongo.errors import DuplicateKeyError
        
        # Create first vehicle
        repository.create(sample_vehicle)
        
        # Try to create duplicate placa
        duplicate = sample_vehicle.copy()
        duplicate["numero_economico"] = "ECO-002"
        
        with pytest.raises(DuplicateKeyError):
            repository.create(duplicate)

    def test_numero_economico_unique_index_enforced(self, repository, sample_vehicle):
        """Verify unique index on numero_economico is enforced"""
        from pymongo.errors import DuplicateKeyError
        
        # Create first vehicle
        repository.create(sample_vehicle)
        
        # Try to create duplicate numero_economico
        duplicate = sample_vehicle.copy()
        duplicate["placa"] = "XYZ789"
        
        with pytest.raises(DuplicateKeyError):
            repository.create(duplicate)

    def test_repository_initializes_indexes(self, repository):
        """Verify repository initializes unique indexes on collection"""
        # Indexes should be created automatically in repository.__init__
        index_info = repository.vehicles_collection.index_information()
        
        # Check if placa index exists
        placa_indexed = any("placa" in str(idx) for idx in index_info.values())
        assert placa_indexed, "placa field should be indexed"
        
        # Check if numero_economico index exists
        eco_indexed = any("numero_economico" in str(idx) for idx in index_info.values())
        assert eco_indexed, "numero_economico field should be indexed"
