"""
RED PHASE: T007 - Implement Vehicle Service Layer

Failing tests based on T007 acceptance criteria.

Acceptance Criteria to verify:
- create_vehicle(data) validates all fields and creates vehicle
- get_vehicle(id) retrieves single vehicle with validation
- list_vehicles(limit, offset) returns paginated list
- update_vehicle(id, data) validates and updates vehicle
- delete_vehicle(id) removes vehicle
- Service never exposes database errors directly
- All validation errors include field-level details
- Handles duplicate numero_economico and placa errors gracefully
"""

import pytest
from datetime import date
from bson import ObjectId


class TestT007VehicleService:
    """Test suite for T007: Vehicle Service Layer"""

    @pytest.fixture
    def service(self):
        """Create service instance for testing"""
        from src.services.vehicle_service import VehicleService
        from src.repositories.vehicle_repository import VehicleRepository
        
        # Clear collection
        repo = VehicleRepository()
        repo.vehicles_collection.delete_many({})
        
        return VehicleService()

    @pytest.fixture
    def valid_vehicle_data(self):
        """Valid vehicle data for testing"""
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

    def test_service_has_create_vehicle_method(self, service):
        """Verify service has create_vehicle method"""
        assert hasattr(service, "create_vehicle")
        assert callable(service.create_vehicle)

    def test_create_vehicle_validates_and_creates(self, service, valid_vehicle_data):
        """Verify create_vehicle() validates and creates vehicle"""
        result = service.create_vehicle(valid_vehicle_data)
        
        assert result is not None
        assert "id" in result
        assert result["placa"] == "ABC123"

    def test_create_vehicle_validates_placa(self, service, valid_vehicle_data):
        """Verify create_vehicle() validates placa field"""
        from src.utils.errors import ValidationError
        
        invalid_data = valid_vehicle_data.copy()
        invalid_data["placa"] = "INVALID"
        
        with pytest.raises(ValidationError):
            service.create_vehicle(invalid_data)

    def test_create_vehicle_validates_anno(self, service, valid_vehicle_data):
        """Verify create_vehicle() validates anno field"""
        from src.utils.errors import ValidationError
        
        invalid_data = valid_vehicle_data.copy()
        invalid_data["anno"] = 1989
        
        with pytest.raises(ValidationError):
            service.create_vehicle(invalid_data)

    def test_create_vehicle_validates_tipo_vehiculo(self, service, valid_vehicle_data):
        """Verify create_vehicle() validates tipo_vehiculo enum"""
        from src.utils.errors import ValidationError
        
        invalid_data = valid_vehicle_data.copy()
        invalid_data["tipo_vehiculo"] = "INVALID_TYPE"
        
        with pytest.raises(ValidationError):
            service.create_vehicle(invalid_data)

    def test_create_vehicle_handles_duplicate_placa(self, service, valid_vehicle_data):
        """Verify create_vehicle() handles duplicate placa gracefully"""
        from src.utils.errors import ValidationError
        
        # Create first vehicle
        service.create_vehicle(valid_vehicle_data)
        
        # Try to create duplicate placa
        duplicate = valid_vehicle_data.copy()
        duplicate["numero_economico"] = "ECO-002"
        
        with pytest.raises(ValidationError) as exc_info:
            service.create_vehicle(duplicate)
        
        assert "placa" in str(exc_info.value).lower() or "duplicate" in str(exc_info.value).lower()

    def test_create_vehicle_handles_duplicate_numero_economico(self, service, valid_vehicle_data):
        """Verify create_vehicle() handles duplicate numero_economico gracefully"""
        from src.utils.errors import ValidationError
        
        # Create first vehicle
        service.create_vehicle(valid_vehicle_data)
        
        # Try to create duplicate numero_economico
        duplicate = valid_vehicle_data.copy()
        duplicate["placa"] = "XYZ789"
        
        with pytest.raises(ValidationError) as exc_info:
            service.create_vehicle(duplicate)
        
        assert "numero_economico" in str(exc_info.value).lower() or "duplicate" in str(exc_info.value).lower()

    def test_get_vehicle_retrieves_vehicle(self, service, valid_vehicle_data):
        """Verify get_vehicle() retrieves vehicle by ID"""
        created = service.create_vehicle(valid_vehicle_data)
        
        vehicle = service.get_vehicle(created["id"])
        assert vehicle is not None
        assert vehicle["placa"] == "ABC123"

    def test_get_vehicle_raises_not_found(self, service):
        """Verify get_vehicle() raises NotFoundError for invalid ID"""
        from src.utils.errors import NotFoundError
        
        fake_id = str(ObjectId())
        with pytest.raises(NotFoundError):
            service.get_vehicle(fake_id)

    def test_list_vehicles_returns_paginated_list(self, service, valid_vehicle_data):
        """Verify list_vehicles() returns paginated list"""
        # Create 3 vehicles
        for i in range(3):
            vehicle = valid_vehicle_data.copy()
            vehicle["placa"] = f"ABC{100+i}"
            vehicle["numero_economico"] = f"ECO-{i:03d}"
            service.create_vehicle(vehicle)
        
        vehicles, total = service.list_vehicles(limit=10, offset=0)
        assert len(vehicles) == 3
        assert total == 3

    def test_list_vehicles_respects_limit(self, service, valid_vehicle_data):
        """Verify list_vehicles() respects limit parameter"""
        for i in range(5):
            vehicle = valid_vehicle_data.copy()
            vehicle["placa"] = f"ABC{100+i}"
            vehicle["numero_economico"] = f"ECO-{i:03d}"
            service.create_vehicle(vehicle)
        
        vehicles, total = service.list_vehicles(limit=2, offset=0)
        assert len(vehicles) == 2
        assert total == 5

    def test_list_vehicles_respects_offset(self, service, valid_vehicle_data):
        """Verify list_vehicles() respects offset parameter"""
        for i in range(5):
            vehicle = valid_vehicle_data.copy()
            vehicle["placa"] = f"ABC{100+i}"
            vehicle["numero_economico"] = f"ECO-{i:03d}"
            service.create_vehicle(vehicle)
        
        vehicles, total = service.list_vehicles(limit=10, offset=2)
        assert len(vehicles) == 3
        assert total == 5

    def test_update_vehicle_validates_and_updates(self, service, valid_vehicle_data):
        """Verify update_vehicle() validates and updates vehicle"""
        created = service.create_vehicle(valid_vehicle_data)
        
        update_data = {"marca": "Volvo", "modelo": "FH16"}
        updated = service.update_vehicle(created["id"], update_data)
        
        assert updated is not None
        assert updated["marca"] == "Volvo"
        assert updated["modelo"] == "FH16"
        assert updated["placa"] == "ABC123"

    def test_update_vehicle_validates_fields(self, service, valid_vehicle_data):
        """Verify update_vehicle() validates update data"""
        from src.utils.errors import ValidationError
        
        created = service.create_vehicle(valid_vehicle_data)
        
        invalid_update = {"anno": 1989}
        with pytest.raises(ValidationError):
            service.update_vehicle(created["id"], invalid_update)

    def test_update_vehicle_raises_not_found(self, service):
        """Verify update_vehicle() raises NotFoundError for invalid ID"""
        from src.utils.errors import NotFoundError
        
        fake_id = str(ObjectId())
        with pytest.raises(NotFoundError):
            service.update_vehicle(fake_id, {"marca": "New"})

    def test_delete_vehicle_removes_vehicle(self, service, valid_vehicle_data):
        """Verify delete_vehicle() removes vehicle"""
        created = service.create_vehicle(valid_vehicle_data)
        
        result = service.delete_vehicle(created["id"])
        assert result is True
        
        # Verify deleted
        from src.utils.errors import NotFoundError
        with pytest.raises(NotFoundError):
            service.get_vehicle(created["id"])

    def test_delete_vehicle_raises_not_found(self, service):
        """Verify delete_vehicle() raises NotFoundError for invalid ID"""
        from src.utils.errors import NotFoundError
        
        fake_id = str(ObjectId())
        with pytest.raises(NotFoundError):
            service.delete_vehicle(fake_id)

    def test_service_never_exposes_database_errors(self, service):
        """Verify service doesn't expose raw database errors"""
        # Try invalid ObjectId format
        from src.utils.errors import ValidationError, NotFoundError
        
        with pytest.raises((ValidationError, NotFoundError)):
            service.get_vehicle("invalid-id-format")

    def test_validation_errors_include_field_details(self, service, valid_vehicle_data):
        """Verify validation errors include field-level details"""
        from src.utils.errors import ValidationError
        
        invalid_data = valid_vehicle_data.copy()
        invalid_data["placa"] = "INVALID"
        
        try:
            service.create_vehicle(invalid_data)
        except ValidationError as e:
            response = e.to_dict()
            assert "field" in response.get("placa", {}) or "placa" in str(response)
