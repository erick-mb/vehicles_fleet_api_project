"""
RED PHASE: T004 - Implement Vehicle Data Models and Schemas

Failing tests based on T004 acceptance criteria.

Acceptance Criteria to verify:
- VehicleCreateRequest schema validates all required fields
- VehicleResponse schema includes all fields (required + optional)
- VehicleUpdateRequest schema allows partial updates
- PaginatedResponse schema for list endpoints
- All schemas have proper type hints and documentation
- Enums for tipo_vehiculo and estado_vehiculo defined
"""

import pytest
from datetime import datetime, date
from enum import Enum


class TestT004VehicleModels:
    """Test suite for T004: Vehicle Data Models and Schemas"""

    def test_vehicle_type_enum_defined(self):
        """Verify VehicleType enum is defined with all required values"""
        from src.models.schemas import VehicleType
        
        assert isinstance(VehicleType, type)
        assert issubclass(VehicleType, Enum)
        assert hasattr(VehicleType, "TRACTOR_TRUCK")
        assert hasattr(VehicleType, "RIGID_TRUCK")
        assert hasattr(VehicleType, "TRAILER")
        assert hasattr(VehicleType, "DOLLY")

    def test_vehicle_status_enum_defined(self):
        """Verify VehicleStatus enum is defined with all required values"""
        from src.models.schemas import VehicleStatus
        
        assert isinstance(VehicleStatus, type)
        assert issubclass(VehicleStatus, Enum)
        assert hasattr(VehicleStatus, "ACTIVE")
        assert hasattr(VehicleStatus, "IN_MAINTENANCE")
        assert hasattr(VehicleStatus, "OUT_OF_SERVICE")

    def test_vehicle_create_request_has_required_fields(self):
        """Verify VehicleCreateRequest has all required fields"""
        from src.models.schemas import VehicleCreateRequest
        
        # Get field names from the model
        required_fields = {
            "placa", "numero_economico", "marca", "modelo", "anno",
            "tipo_vehiculo", "capacidad_carga_kg", "numero_serie",
            "estado_vehiculo", "poliza_seguro", "vigencia_seguro"
        }
        
        model_fields = set(VehicleCreateRequest.model_fields.keys())
        assert required_fields.issubset(model_fields), \
            f"Missing required fields: {required_fields - model_fields}"

    def test_vehicle_create_request_validates_placa_format(self):
        """Verify VehicleCreateRequest validates placa format (ABC123)"""
        from src.models.schemas import VehicleCreateRequest
        from pydantic import ValidationError
        
        # Valid placa
        valid_data = {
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
            "vigencia_seguro": "2026-12-31"
        }
        request = VehicleCreateRequest(**valid_data)
        assert request.placa == "ABC123"
        
        # Invalid placa (too short)
        invalid_data = valid_data.copy()
        invalid_data["placa"] = "AB12"
        with pytest.raises(ValidationError):
            VehicleCreateRequest(**invalid_data)

    def test_vehicle_create_request_validates_year_range(self):
        """Verify VehicleCreateRequest validates anno (1990 <= anno <= current_year)"""
        from src.models.schemas import VehicleCreateRequest
        from pydantic import ValidationError
        
        valid_data = {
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
            "vigencia_seguro": "2026-12-31"
        }
        
        # Valid year
        request = VehicleCreateRequest(**valid_data)
        assert request.anno == 2021
        
        # Year too old (before 1990)
        invalid_data = valid_data.copy()
        invalid_data["anno"] = 1989
        with pytest.raises(ValidationError):
            VehicleCreateRequest(**invalid_data)

    def test_vehicle_response_includes_id_and_timestamps(self):
        """Verify VehicleResponse includes id, fecha_alta, and optional timestamps"""
        from src.models.schemas import VehicleResponse
        
        response_fields = set(VehicleResponse.model_fields.keys())
        assert "id" in response_fields, "VehicleResponse missing 'id' field"
        assert "fecha_alta" in response_fields, "VehicleResponse missing 'fecha_alta' field"

    def test_vehicle_update_request_allows_partial_updates(self):
        """Verify VehicleUpdateRequest allows partial field updates"""
        from src.models.schemas import VehicleUpdateRequest
        
        # Should accept partial updates (all fields optional)
        partial_update = {"marca": "New Marca"}
        request = VehicleUpdateRequest(**partial_update)
        assert request.marca == "New Marca"
        
        # Should accept empty update
        empty_update = {}
        request = VehicleUpdateRequest(**empty_update)
        assert request.dict(exclude_unset=True) == {}

    def test_paginated_response_schema_exists(self):
        """Verify PaginatedResponse schema exists with required structure"""
        from src.models.schemas import PaginatedResponse
        
        fields = PaginatedResponse.model_fields
        assert "items" in fields, "PaginatedResponse missing 'items' field"
        assert "total" in fields, "PaginatedResponse missing 'total' field"
        assert "limit" in fields, "PaginatedResponse missing 'limit' field"
        assert "offset" in fields, "PaginatedResponse missing 'offset' field"

    def test_paginated_response_generic_type(self):
        """Verify PaginatedResponse is generic and works with VehicleResponse"""
        from src.models.schemas import PaginatedResponse, VehicleResponse
        from typing import get_args
        
        # PaginatedResponse should be generic
        paginated = PaginatedResponse[VehicleResponse](
            items=[],
            total=0,
            limit=10,
            offset=0
        )
        assert paginated.total == 0
        assert len(paginated.items) == 0

    def test_all_schemas_have_type_hints(self):
        """Verify all schemas have proper type hints"""
        from src.models.schemas import (
            VehicleCreateRequest, VehicleResponse, VehicleUpdateRequest, PaginatedResponse
        )
        
        for schema in [VehicleCreateRequest, VehicleResponse, VehicleUpdateRequest]:
            assert hasattr(schema, "model_fields"), f"{schema.__name__} missing type hints"
            assert len(schema.model_fields) > 0, f"{schema.__name__} has no fields"

    def test_vehicle_create_request_validates_enum_values(self):
        """Verify VehicleCreateRequest validates tipo_vehiculo and estado_vehiculo enums"""
        from src.models.schemas import VehicleCreateRequest
        from pydantic import ValidationError
        
        valid_data = {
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
            "vigencia_seguro": "2026-12-31"
        }
        
        request = VehicleCreateRequest(**valid_data)
        assert request.tipo_vehiculo == "TRACTOR_TRUCK"
        
        # Invalid enum value
        invalid_data = valid_data.copy()
        invalid_data["tipo_vehiculo"] = "INVALID_TYPE"
        with pytest.raises(ValidationError):
            VehicleCreateRequest(**invalid_data)

    def test_vehicle_response_json_schema(self):
        """Verify VehicleResponse generates valid JSON schema"""
        from src.models.schemas import VehicleResponse
        
        schema = VehicleResponse.model_json_schema()
        assert "properties" in schema, "JSON schema missing properties"
        assert "required" in schema, "JSON schema missing required fields"
        assert len(schema["required"]) > 0, "No required fields defined"

    def test_vehicle_create_request_json_serializable(self):
        """Verify VehicleCreateRequest instances are JSON serializable"""
        from src.models.schemas import VehicleCreateRequest
        import json
        
        valid_data = {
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
            "vigencia_seguro": "2026-12-31"
        }
        
        request = VehicleCreateRequest(**valid_data)
        json_str = request.model_dump_json()
        parsed = json.loads(json_str)
        assert parsed["placa"] == "ABC123"
