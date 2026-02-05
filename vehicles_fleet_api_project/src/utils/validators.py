"""Validation functions for vehicle fields"""

from datetime import date, datetime
from typing import Union

from src.utils.errors import ValidationError
from src.models.schemas import VehicleType, VehicleStatus


def validate_placa(value: str) -> str:
    """
    Validate license plate format (ABC123: 3 letters + 3 numbers).

    Args:
        value: Plate value to validate

    Returns:
        str: Validated and normalized plate

    Raises:
        ValidationError: If format is invalid
    """
    if not value or len(value) != 6:
        raise ValidationError(
            detail="Placa must be exactly 6 characters",
            extra_data={"field": "placa"},
        )

    if not value[:3].isalpha() or not value[3:].isdigit():
        raise ValidationError(
            detail="Placa format must be ABC123 (3 letters + 3 numbers)",
            extra_data={"field": "placa"},
        )

    return value.upper()


def validate_numero_economico(value: str) -> str:
    """
    Validate fleet number format and uniqueness.

    Args:
        value: Fleet number to validate

    Returns:
        str: Validated fleet number

    Raises:
        ValidationError: If format is invalid
    """
    if not value or not value.strip():
        raise ValidationError(
            detail="Numero economico cannot be empty",
            extra_data={"field": "numero_economico"},
        )

    if len(value) > 20:
        raise ValidationError(
            detail="Numero economico must be at most 20 characters",
            extra_data={"field": "numero_economico"},
        )

    return value


def validate_anno(value: int) -> int:
    """
    Validate vehicle year (1990 <= year <= current_year).

    Args:
        value: Year to validate

    Returns:
        int: Validated year

    Raises:
        ValidationError: If year is out of range
    """
    current_year = datetime.now().year

    if value < 1990:
        raise ValidationError(
            detail="Year must be 1990 or later",
            extra_data={"field": "anno"},
        )

    if value > current_year:
        raise ValidationError(
            detail=f"Year cannot be in the future (max {current_year})",
            extra_data={"field": "anno"},
        )

    return value


def validate_tipo_vehiculo(value: str) -> str:
    """
    Validate vehicle type against ENUM values.

    Args:
        value: Vehicle type to validate

    Returns:
        str: Validated vehicle type

    Raises:
        ValidationError: If type is not valid ENUM value
    """
    valid_types = [e.value for e in VehicleType]

    if value not in valid_types:
        raise ValidationError(
            detail=f"Tipo vehiculo must be one of: {', '.join(valid_types)}",
            extra_data={"field": "tipo_vehiculo"},
        )

    return value


def validate_estado_vehiculo(value: str) -> str:
    """
    Validate vehicle status against ENUM values.

    Args:
        value: Vehicle status to validate

    Returns:
        str: Validated vehicle status

    Raises:
        ValidationError: If status is not valid ENUM value
    """
    valid_statuses = [e.value for e in VehicleStatus]

    if value not in valid_statuses:
        raise ValidationError(
            detail=f"Estado vehiculo must be one of: {', '.join(valid_statuses)}",
            extra_data={"field": "estado_vehiculo"},
        )

    return value


def validate_capacidad_carga_kg(value: Union[int, float]) -> float:
    """
    Validate load capacity (0 < capacity <= 100000).

    Args:
        value: Load capacity to validate

    Returns:
        float: Validated load capacity

    Raises:
        ValidationError: If capacity is invalid
    """
    if value <= 0:
        raise ValidationError(
            detail="Capacidad carga must be greater than 0",
            extra_data={"field": "capacidad_carga_kg"},
        )

    if value > 100000:
        raise ValidationError(
            detail="Capacidad carga cannot exceed 100000 kg",
            extra_data={"field": "capacidad_carga_kg"},
        )

    return float(value)


def validate_vigencia_seguro(value: date) -> date:
    """
    Validate insurance expiration date (must be in the future).

    Args:
        value: Insurance expiration date to validate

    Returns:
        date: Validated date

    Raises:
        ValidationError: If date is not in the future
    """
    today = date.today()

    if value <= today:
        raise ValidationError(
            detail="Insurance expiration date must be in the future",
            extra_data={"field": "vigencia_seguro"},
        )

    return value
