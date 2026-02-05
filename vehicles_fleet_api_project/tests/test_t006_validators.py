"""
RED PHASE: T006 - Implement Vehicle Validators

Failing tests based on T006 acceptance criteria.

Acceptance Criteria to verify:
- validate_placa() enforces 6-char alphanumeric format
- validate_numero_economico() checks uniqueness and format
- validate_anno() ensures 1990 <= year <= current_year
- validate_tipo_vehiculo() validates against ENUM values
- validate_estado_vehiculo() validates against ENUM values
- validate_capacidad_carga_kg() enforces positive numbers
- validate_vigencia_seguro() ensures future dates
- All validators raise ValidationError with descriptive messages
- Validators can be unit tested independently
"""

import pytest
from datetime import date, datetime


class TestT006Validators:
    """Test suite for T006: Vehicle Validators"""

    def test_validate_placa_accepts_valid_format(self):
        """Verify validate_placa() accepts valid ABC123 format"""
        from src.utils.validators import validate_placa
        
        result = validate_placa("ABC123")
        assert result == "ABC123"

    def test_validate_placa_rejects_invalid_length(self):
        """Verify validate_placa() rejects plates not 6 chars"""
        from src.utils.validators import validate_placa
        from src.utils.errors import ValidationError
        
        with pytest.raises(ValidationError):
            validate_placa("ABC12")
        
        with pytest.raises(ValidationError):
            validate_placa("ABC1234")

    def test_validate_placa_rejects_wrong_format(self):
        """Verify validate_placa() requires 3 letters + 3 numbers"""
        from src.utils.validators import validate_placa
        from src.utils.errors import ValidationError
        
        with pytest.raises(ValidationError):
            validate_placa("1BC123")  # Number first
        
        with pytest.raises(ValidationError):
            validate_placa("ABCDEF")  # All letters
        
        with pytest.raises(ValidationError):
            validate_placa("123456")  # All numbers

    def test_validate_numero_economico_accepts_valid_format(self):
        """Verify validate_numero_economico() accepts valid formats"""
        from src.utils.validators import validate_numero_economico
        
        result = validate_numero_economico("ECO-001")
        assert result == "ECO-001"
        
        result = validate_numero_economico("TRUCK001")
        assert result == "TRUCK001"

    def test_validate_numero_economico_rejects_invalid_length(self):
        """Verify validate_numero_economico() enforces max 20 chars"""
        from src.utils.validators import validate_numero_economico
        from src.utils.errors import ValidationError
        
        with pytest.raises(ValidationError):
            validate_numero_economico("A" * 21)

    def test_validate_numero_economico_rejects_empty(self):
        """Verify validate_numero_economico() rejects empty string"""
        from src.utils.validators import validate_numero_economico
        from src.utils.errors import ValidationError
        
        with pytest.raises(ValidationError):
            validate_numero_economico("")

    def test_validate_anno_accepts_valid_year(self):
        """Verify validate_anno() accepts years 1990-current"""
        from src.utils.validators import validate_anno
        from datetime import datetime
        
        current_year = datetime.now().year
        
        result = validate_anno(1990)
        assert result == 1990
        
        result = validate_anno(2021)
        assert result == 2021
        
        result = validate_anno(current_year)
        assert result == current_year

    def test_validate_anno_rejects_before_1990(self):
        """Verify validate_anno() rejects years before 1990"""
        from src.utils.validators import validate_anno
        from src.utils.errors import ValidationError
        
        with pytest.raises(ValidationError):
            validate_anno(1989)
        
        with pytest.raises(ValidationError):
            validate_anno(1950)

    def test_validate_anno_rejects_future_years(self):
        """Verify validate_anno() rejects future years"""
        from src.utils.validators import validate_anno
        from src.utils.errors import ValidationError
        from datetime import datetime
        
        future_year = datetime.now().year + 1
        
        with pytest.raises(ValidationError):
            validate_anno(future_year)

    def test_validate_tipo_vehiculo_accepts_valid_values(self):
        """Verify validate_tipo_vehiculo() accepts valid ENUM values"""
        from src.utils.validators import validate_tipo_vehiculo
        
        result = validate_tipo_vehiculo("TRACTOR_TRUCK")
        assert result == "TRACTOR_TRUCK"
        
        result = validate_tipo_vehiculo("RIGID_TRUCK")
        assert result == "RIGID_TRUCK"
        
        result = validate_tipo_vehiculo("TRAILER")
        assert result == "TRAILER"
        
        result = validate_tipo_vehiculo("DOLLY")
        assert result == "DOLLY"

    def test_validate_tipo_vehiculo_rejects_invalid_value(self):
        """Verify validate_tipo_vehiculo() rejects invalid values"""
        from src.utils.validators import validate_tipo_vehiculo
        from src.utils.errors import ValidationError
        
        with pytest.raises(ValidationError):
            validate_tipo_vehiculo("INVALID_TYPE")
        
        with pytest.raises(ValidationError):
            validate_tipo_vehiculo("Car")

    def test_validate_estado_vehiculo_accepts_valid_values(self):
        """Verify validate_estado_vehiculo() accepts valid ENUM values"""
        from src.utils.validators import validate_estado_vehiculo
        
        result = validate_estado_vehiculo("ACTIVE")
        assert result == "ACTIVE"
        
        result = validate_estado_vehiculo("IN_MAINTENANCE")
        assert result == "IN_MAINTENANCE"
        
        result = validate_estado_vehiculo("OUT_OF_SERVICE")
        assert result == "OUT_OF_SERVICE"

    def test_validate_estado_vehiculo_rejects_invalid_value(self):
        """Verify validate_estado_vehiculo() rejects invalid values"""
        from src.utils.validators import validate_estado_vehiculo
        from src.utils.errors import ValidationError
        
        with pytest.raises(ValidationError):
            validate_estado_vehiculo("BROKEN")
        
        with pytest.raises(ValidationError):
            validate_estado_vehiculo("DELETED")

    def test_validate_capacidad_carga_kg_accepts_positive(self):
        """Verify validate_capacidad_carga_kg() accepts positive numbers"""
        from src.utils.validators import validate_capacidad_carga_kg
        
        result = validate_capacidad_carga_kg(1000.0)
        assert result == 1000.0
        
        result = validate_capacidad_carga_kg(28500.5)
        assert result == 28500.5

    def test_validate_capacidad_carga_kg_rejects_zero(self):
        """Verify validate_capacidad_carga_kg() rejects zero"""
        from src.utils.validators import validate_capacidad_carga_kg
        from src.utils.errors import ValidationError
        
        with pytest.raises(ValidationError):
            validate_capacidad_carga_kg(0)

    def test_validate_capacidad_carga_kg_rejects_negative(self):
        """Verify validate_capacidad_carga_kg() rejects negative numbers"""
        from src.utils.validators import validate_capacidad_carga_kg
        from src.utils.errors import ValidationError
        
        with pytest.raises(ValidationError):
            validate_capacidad_carga_kg(-100)

    def test_validate_capacidad_carga_kg_enforces_max(self):
        """Verify validate_capacidad_carga_kg() enforces max 100000"""
        from src.utils.validators import validate_capacidad_carga_kg
        from src.utils.errors import ValidationError
        
        result = validate_capacidad_carga_kg(100000)
        assert result == 100000
        
        with pytest.raises(ValidationError):
            validate_capacidad_carga_kg(100001)

    def test_validate_vigencia_seguro_accepts_future_date(self):
        """Verify validate_vigencia_seguro() accepts future dates"""
        from src.utils.validators import validate_vigencia_seguro
        from datetime import date, timedelta
        
        future_date = date.today() + timedelta(days=365)
        result = validate_vigencia_seguro(future_date)
        assert result == future_date

    def test_validate_vigencia_seguro_rejects_past_date(self):
        """Verify validate_vigencia_seguro() rejects past dates"""
        from src.utils.validators import validate_vigencia_seguro
        from src.utils.errors import ValidationError
        from datetime import date, timedelta
        
        past_date = date.today() - timedelta(days=1)
        with pytest.raises(ValidationError):
            validate_vigencia_seguro(past_date)

    def test_validate_vigencia_seguro_rejects_today(self):
        """Verify validate_vigencia_seguro() rejects today's date"""
        from src.utils.validators import validate_vigencia_seguro
        from src.utils.errors import ValidationError
        from datetime import date
        
        with pytest.raises(ValidationError):
            validate_vigencia_seguro(date.today())

    def test_validators_raise_validation_error(self):
        """Verify all validators raise ValidationError with messages"""
        from src.utils.validators import validate_placa
        from src.utils.errors import ValidationError
        
        try:
            validate_placa("INVALID")
        except ValidationError as e:
            assert e.error_code == "VALIDATION_ERROR"
            assert len(e.detail) > 0
        else:
            pytest.fail("Should raise ValidationError")
