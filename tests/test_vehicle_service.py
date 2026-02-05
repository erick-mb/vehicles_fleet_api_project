"""
T014: Vehicle Service Layer Unit Tests
Tests vehicle_service.py with mocked repository dependencies.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, date

from src.utils.errors import ValidationError, NotFoundError, DatabaseError
from src.utils.validators import (
    validate_placa, validate_numero_economico, validate_anno,
    validate_tipo_vehiculo, validate_estado_vehiculo,
    validate_capacidad_carga_kg, validate_vigencia_seguro
)


@pytest.fixture
def mock_repository():
    """Provide a mocked repository."""
    return Mock()


@pytest.fixture
def service_with_mocked_repo(mock_repository):
    """Provide VehicleService with mocked repository."""
    with patch('src.services.vehicle_service.VehicleRepository') as mock_repo_class:
        mock_repo_class.return_value = mock_repository
        from src.services.vehicle_service import VehicleService
        service = VehicleService()
        service.repository = mock_repository
        return service


class TestVehicleServiceCreateVehicle:
    """Test create_vehicle method with mocked repository."""
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_create_vehicle_with_valid_data(self, mock_repo_class):
        """Test create_vehicle with valid input."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        inserted_id = "507f1f77bcf86cd799439011"
        vehicle_data = {
            "_id": inserted_id,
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
            "fecha_alta": datetime.utcnow()
        }
        
        # create returns the inserted ID
        mock_repo.create.return_value = inserted_id
        # find_by_id returns the full vehicle
        mock_repo.find_by_id.return_value = vehicle_data
        
        service = VehicleService()
        
        data = {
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
            "vigencia_seguro": "2026-12-31"
        }
        
        result = service.create_vehicle(data)
        assert result["id"] == inserted_id
        assert result["placa"] == "ABC123"
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_create_vehicle_with_invalid_placa(self, mock_repo_class):
        """Test create_vehicle rejects invalid placa format."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        service = VehicleService()
        
        data = {
            "placa": "INVALID",  # Invalid format
            "numero_economico": "ECO-001",
            "marca": "Freightliner",
            "modelo": "Cascadia",
            "anno": 2021,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "capacidad_carga_kg": 28500.0,
            "numero_serie": "VIN-001",
            "estado_vehiculo": "ACTIVE",
            "poliza_seguro": "POL-001",
            "vigencia_seguro": "2026-12-31"
        }
        
        with pytest.raises(ValidationError):
            service.create_vehicle(data)
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_create_vehicle_with_invalid_anno(self, mock_repo_class):
        """Test create_vehicle rejects invalid year."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        service = VehicleService()
        
        data = {
            "placa": "ABC123",
            "numero_economico": "ECO-001",
            "marca": "Freightliner",
            "modelo": "Cascadia",
            "anno": 1989,  # Before 1990
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "capacidad_carga_kg": 28500.0,
            "numero_serie": "VIN-001",
            "estado_vehiculo": "ACTIVE",
            "poliza_seguro": "POL-001",
            "vigencia_seguro": "2026-12-31"
        }
        
        with pytest.raises(ValidationError):
            service.create_vehicle(data)
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_create_vehicle_with_duplicate_placa(self, mock_repo_class):
        """Test create_vehicle handles duplicate placa."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.create.side_effect = ValidationError(
            detail="Duplicate key error",
            extra_data={"placa": "ABC123"}
        )
        
        service = VehicleService()
        
        data = {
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
            "vigencia_seguro": "2026-12-31"
        }
        
        with pytest.raises(ValidationError):
            service.create_vehicle(data)


class TestVehicleServiceGetVehicle:
    """Test get_vehicle method with mocked repository."""
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_get_vehicle_with_valid_id(self, mock_repo_class):
        """Test get_vehicle with existing vehicle."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        service = VehicleService()
        mock_repo.find_by_id.return_value = {
            "_id": "507f1f77bcf86cd799439011",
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
            "fecha_alta": datetime.utcnow()
        }
        
        result = service.get_vehicle("507f1f77bcf86cd799439011")
        assert result["id"] == "507f1f77bcf86cd799439011"
        assert result["placa"] == "ABC123"
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_get_vehicle_with_nonexistent_id(self, mock_repo_class):
        """Test get_vehicle raises NotFoundError for missing vehicle."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.find_by_id.side_effect = NotFoundError(
            detail="Vehicle not found",
            resource_id="nonexistent"
        )
        
        service = VehicleService()
        
        with pytest.raises(NotFoundError):
            service.get_vehicle("nonexistent")
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_get_vehicle_with_invalid_objectid(self, mock_repo_class):
        """Test get_vehicle with invalid ObjectId format."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.find_by_id.side_effect = DatabaseError(
            "Invalid ObjectId format"
        )
        
        service = VehicleService()
        
        with pytest.raises(ValidationError):
            service.get_vehicle("invalid_id")


class TestVehicleServiceListVehicles:
    """Test list_vehicles method with mocked repository."""
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_list_vehicles_default_pagination(self, mock_repo_class):
        """Test list_vehicles with default limit and offset."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        vehicles = [
            {
                "_id": "507f1f77bcf86cd799439011",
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
                "fecha_alta": datetime.utcnow()
            }
        ]
        mock_repo.find_all.return_value = (vehicles, 1)
        
        service = VehicleService()
        results, total = service.list_vehicles(limit=10, offset=0)
        assert len(results) == 1
        assert total == 1
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_list_vehicles_with_offset(self, mock_repo_class):
        """Test list_vehicles with offset pagination."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.find_all.return_value = ([], 100)
        
        service = VehicleService()
        results, total = service.list_vehicles(limit=10, offset=20)
        assert len(results) == 0
        assert total == 100
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_list_vehicles_respects_limit(self, mock_repo_class):
        """Test list_vehicles respects limit parameter."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.find_all.return_value = ([], 50)
        
        service = VehicleService()
        service.list_vehicles(limit=5, offset=0)
        mock_repo.find_all.assert_called_once()


class TestVehicleServiceUpdateVehicle:
    """Test update_vehicle method with mocked repository."""
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_update_vehicle_single_field(self, mock_repo_class):
        """Test update_vehicle with single field update."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        original_date = datetime.utcnow()
        mock_repo.find_by_id.return_value = {
            "_id": "507f1f77bcf86cd799439011",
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
            "fecha_alta": original_date
        }
        mock_repo.update.return_value = {
            "_id": "507f1f77bcf86cd799439011",
            "placa": "ABC123",
            "numero_economico": "ECO-001",
            "marca": "Volvo",
            "modelo": "Cascadia",
            "anno": 2021,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "capacidad_carga_kg": 28500.0,
            "numero_serie": "VIN-001",
            "estado_vehiculo": "ACTIVE",
            "poliza_seguro": "POL-001",
            "vigencia_seguro": "2026-12-31",
            "fecha_alta": original_date
        }
        
        service = VehicleService()
        result = service.update_vehicle("507f1f77bcf86cd799439011", {"marca": "Volvo"})
        assert result["marca"] == "Volvo"
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_update_vehicle_partial_update(self, mock_repo_class):
        """Test update_vehicle allows partial updates."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        original_date = datetime.utcnow()
        mock_repo.find_by_id.return_value = {
            "_id": "507f1f77bcf86cd799439011",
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
            "fecha_alta": original_date
        }
        mock_repo.update.return_value = {
            "_id": "507f1f77bcf86cd799439011",
            "placa": "ABC123",
            "numero_economico": "ECO-001",
            "marca": "Freightliner",
            "modelo": "Cascadia",
            "anno": 2021,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "capacidad_carga_kg": 30000.0,
            "numero_serie": "VIN-001",
            "estado_vehiculo": "ACTIVE",
            "poliza_seguro": "POL-001",
            "vigencia_seguro": "2026-12-31",
            "fecha_alta": original_date
        }
        
        service = VehicleService()
        result = service.update_vehicle("507f1f77bcf86cd799439011", {"capacidad_carga_kg": 30000.0})
        assert result["capacidad_carga_kg"] == 30000.0
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_update_vehicle_protects_id(self, mock_repo_class):
        """Test update_vehicle prevents updating _id."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        original_date = datetime.utcnow()
        mock_repo.find_by_id.return_value = {
            "_id": "507f1f77bcf86cd799439011",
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
            "fecha_alta": original_date
        }
        mock_repo.update.return_value = {
            "_id": "507f1f77bcf86cd799439011",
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
            "fecha_alta": original_date
        }
        
        service = VehicleService()
        # Should not raise error, id should be ignored
        result = service.update_vehicle("507f1f77bcf86cd799439011", {"id": "new_id", "marca": "Volvo"})
        assert result["id"] == "507f1f77bcf86cd799439011"  # ID unchanged
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_update_vehicle_protects_fecha_alta(self, mock_repo_class):
        """Test update_vehicle prevents updating fecha_alta."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        original_date = datetime(2023, 1, 1)
        mock_repo.find_by_id.return_value = {
            "_id": "507f1f77bcf86cd799439011",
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
            "fecha_alta": original_date
        }
        mock_repo.update.return_value = {
            "_id": "507f1f77bcf86cd799439011",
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
            "fecha_alta": original_date
        }
        
        service = VehicleService()
        # Should not raise error, fecha_alta should be ignored
        result = service.update_vehicle(
            "507f1f77bcf86cd799439011", 
            {"fecha_alta": "2024-01-01", "marca": "Volvo"}
        )
        assert result["fecha_alta"] == original_date


class TestVehicleServiceDeleteVehicle:
    """Test delete_vehicle method with mocked repository."""
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_delete_vehicle_existing(self, mock_repo_class):
        """Test delete_vehicle with existing vehicle."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        mock_repo.find_by_id.return_value = {
            "_id": "507f1f77bcf86cd799439011",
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
            "fecha_alta": datetime.utcnow()
        }
        mock_repo.delete.return_value = True
        
        service = VehicleService()
        result = service.delete_vehicle("507f1f77bcf86cd799439011")
        assert result is True
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_delete_vehicle_nonexistent(self, mock_repo_class):
        """Test delete_vehicle raises NotFoundError for missing vehicle."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.find_by_id.side_effect = NotFoundError(
            detail="Vehicle not found",
            resource_id="nonexistent"
        )
        
        service = VehicleService()
        
        with pytest.raises(NotFoundError):
            service.delete_vehicle("nonexistent")
    
    @patch('src.services.vehicle_service.VehicleRepository')
    def test_delete_vehicle_invalid_objectid(self, mock_repo_class):
        """Test delete_vehicle with invalid ObjectId format."""
        from src.services.vehicle_service import VehicleService
        
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.find_by_id.side_effect = DatabaseError(
            "Invalid ObjectId format"
        )
        
        service = VehicleService()
        
        with pytest.raises(ValidationError):
            service.delete_vehicle("invalid_id")


class TestValidators:
    """Test individual validator functions."""
    
    def test_validate_placa_valid(self):
        """Test placa validator with valid format."""
        result = validate_placa("ABC123")
        assert result == "ABC123"
    
    def test_validate_placa_invalid(self):
        """Test placa validator with invalid format."""
        with pytest.raises(ValidationError):
            validate_placa("INVALID")
    
    def test_validate_numero_economico_valid(self):
        """Test numero_economico validator with valid format."""
        result = validate_numero_economico("ECO-001")
        assert result == "ECO-001"
    
    def test_validate_numero_economico_too_long(self):
        """Test numero_economico validator rejects too long values."""
        with pytest.raises(ValidationError):
            validate_numero_economico("A" * 51)  # Max 50 chars
    
    def test_validate_anno_valid(self):
        """Test anno validator with valid year."""
        result = validate_anno(2021)
        assert result == 2021
    
    def test_validate_anno_too_old(self):
        """Test anno validator rejects years before 1990."""
        with pytest.raises(ValidationError):
            validate_anno(1989)
    
    def test_validate_tipo_vehiculo_valid(self):
        """Test tipo_vehiculo validator with valid enum."""
        result = validate_tipo_vehiculo("TRACTOR_TRUCK")
        assert result == "TRACTOR_TRUCK"
    
    def test_validate_tipo_vehiculo_invalid(self):
        """Test tipo_vehiculo validator rejects invalid enum."""
        with pytest.raises(ValidationError):
            validate_tipo_vehiculo("INVALID_TYPE")
    
    def test_validate_estado_vehiculo_valid(self):
        """Test estado_vehiculo validator with valid enum."""
        result = validate_estado_vehiculo("ACTIVE")
        assert result == "ACTIVE"
    
    def test_validate_estado_vehiculo_invalid(self):
        """Test estado_vehiculo validator rejects invalid enum."""
        with pytest.raises(ValidationError):
            validate_estado_vehiculo("INVALID_STATUS")
    
    def test_validate_capacidad_carga_kg_valid(self):
        """Test capacidad_carga_kg validator with valid value."""
        result = validate_capacidad_carga_kg(28500.0)
        assert result == 28500.0
    
    def test_validate_capacidad_carga_kg_negative(self):
        """Test capacidad_carga_kg validator rejects negative values."""
        with pytest.raises(ValidationError):
            validate_capacidad_carga_kg(-100.0)
    
    def test_validate_vigencia_seguro_valid(self):
        """Test vigencia_seguro validator with valid date."""
        future_date = date(2026, 12, 31)
        result = validate_vigencia_seguro(future_date)
        assert result == future_date
    
    def test_validate_vigencia_seguro_past(self):
        """Test vigencia_seguro validator rejects past dates."""
        with pytest.raises(ValidationError):
            validate_vigencia_seguro(date(2020, 1, 1))
