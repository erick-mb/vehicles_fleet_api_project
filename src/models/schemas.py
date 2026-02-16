"""Vehicle data models and Pydantic schemas"""

from enum import Enum
from typing import Optional, Generic, TypeVar, List
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator


class VehicleType(str, Enum):
    """Vehicle type enumeration"""

    TRACTOR_TRUCK = "TRACTOR_TRUCK"
    RIGID_TRUCK = "RIGID_TRUCK"
    TRAILER = "TRAILER"
    DOLLY = "DOLLY"


class VehicleStatus(str, Enum):
    """Vehicle status enumeration"""

    ACTIVE = "ACTIVE"
    IN_MAINTENANCE = "IN_MAINTENANCE"
    OUT_OF_SERVICE = "OUT_OF_SERVICE"


class FuelType(str, Enum):
    """Fuel type enumeration"""

    DIESEL = "DIESEL"
    NATURAL_GAS = "NATURAL_GAS"
    ELECTRIC = "ELECTRIC"


class DriverStatus(str, Enum):
    """Driver status enumeration"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class AssignmentStatus(str, Enum):
    """Assignment status enumeration"""

    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# ========================= DRIVER SCHEMAS =========================


class DriverCreateRequest(BaseModel):
    """Request schema for creating a new driver"""

    name: str = Field(..., min_length=1, max_length=100, description="Driver full name")
    license_number: str = Field(
        ..., min_length=8, max_length=13, description="License number (8-13 alphanumeric)"
    )
    phone: str = Field(..., min_length=10, max_length=10, description="Phone (exactly 10 digits)")
    license_expiration_date: str = Field(..., description="License expiration date (ISO 8601)")
    email: Optional[str] = Field(None, description="Email address (optional)")

    @field_validator("license_number")
    @classmethod
    def validate_license_number(cls, v: str) -> str:
        """Validate license_number is alphanumeric and convert to uppercase"""
        if not v.isalnum():
            raise ValueError("License number must be alphanumeric")
        return v.upper()

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """Validate phone is exactly 10 digits"""
        if not v.isdigit() or len(v) != 10:
            raise ValueError("Phone must be exactly 10 digits")
        return v

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        """Validate email format if provided"""
        if v:
            import re

            pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
            if not re.match(pattern, v):
                raise ValueError("Invalid email format")
        return v


class DriverResponse(BaseModel):
    """Response schema for a driver"""

    id: str = Field(..., description="Driver ID (UUID)")
    name: str = Field(..., description="Driver full name")
    license_number: str = Field(..., description="License number")
    phone: str = Field(..., description="Phone number")
    license_expiration_date: str = Field(..., description="License expiration date")
    email: Optional[str] = Field(None, description="Email address")
    status: DriverStatus = Field(..., description="Driver status")
    created_at: str = Field(..., description="Creation timestamp (ISO 8601 UTC)")
    updated_at: str = Field(..., description="Last update timestamp (ISO 8601 UTC)")

    class Config:
        """Pydantic config"""

        from_attributes = True


class DriverUpdateRequest(BaseModel):
    """Request schema for updating a driver (all fields optional)"""

    name: Optional[str] = Field(None, description="Driver full name (max 100 chars)")
    status: Optional[DriverStatus] = Field(None, description="Driver status")
    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone (10 digits)")
    license_number: Optional[str] = Field(None, description="License number (8-13 chars)")
    license_expiration_date: Optional[str] = Field(None, description="License expiration date")

    @field_validator("license_number")
    @classmethod
    def validate_license_number(cls, v: Optional[str]) -> Optional[str]:
        """Validate license_number when provided"""
        if v:
            if not v.isalnum() or len(v) < 8 or len(v) > 13:
                raise ValueError("License number must be 8-13 alphanumeric characters")
            return v.upper()
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Validate phone when provided"""
        if v:
            if not v.isdigit() or len(v) != 10:
                raise ValueError("Phone must be exactly 10 digits")
            return v
        return v

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        """Validate email format when provided"""
        if v:
            import re

            pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
            if not re.match(pattern, v):
                raise ValueError("Invalid email format")
        return v


# ========================= ASSIGNMENT SCHEMAS =========================


class DriverSnapshot(BaseModel):
    """Embedded driver snapshot in assignment"""

    name: str = Field(..., description="Driver name")
    license_number: str = Field(..., description="License number")
    email: Optional[str] = Field(None, description="Email")
    status: DriverStatus = Field(..., description="Driver status")


class VehicleSnapshot(BaseModel):
    """Embedded vehicle snapshot in assignment"""

    marca: str = Field(..., description="Vehicle brand")
    modelo: str = Field(..., description="Vehicle model")
    tipo_vehiculo: VehicleType = Field(..., description="Vehicle type")
    estado_vehiculo: VehicleStatus = Field(..., description="Vehicle status")


class AssignmentCreateRequest(BaseModel):
    """Request schema for creating a new assignment"""

    driver_id: str = Field(..., description="Driver ID (UUID)")
    vehicle_id: str = Field(..., description="Vehicle ID (UUID)")
    start_date: str = Field(..., description="Assignment start date (ISO 8601 UTC)")
    end_date: Optional[str] = Field(None, description="Assignment end date (ISO 8601 UTC, default start + 3 days)")
    status: Optional[AssignmentStatus] = Field(None, description="Initial assignment status")


class AssignmentResponse(BaseModel):
    """Response schema for an assignment"""

    id: str = Field(..., description="Assignment ID (UUID)")
    driver_id: str = Field(..., description="Driver ID")
    vehicle_id: str = Field(..., description="Vehicle ID")
    driver: DriverSnapshot = Field(..., description="Embedded driver snapshot")
    vehicle: VehicleSnapshot = Field(..., description="Embedded vehicle snapshot")
    start_date: str = Field(..., description="Start date")
    end_date: str = Field(..., description="End date")
    status: AssignmentStatus = Field(..., description="Assignment status")
    created_at: str = Field(..., description="Creation timestamp (ISO 8601 UTC)")
    updated_at: str = Field(..., description="Last update timestamp (ISO 8601 UTC)")

    class Config:
        """Pydantic config"""

        from_attributes = True


class AssignmentUpdateRequest(BaseModel):
    """Request schema for updating an assignment"""

    status: Optional[AssignmentStatus] = Field(None, description="Assignment status")
    start_date: Optional[str] = Field(None, description="Assignment start date (ISO 8601 UTC)")
    end_date: Optional[str] = Field(None, description="Assignment end date (ISO 8601 UTC)")


class VehicleCreateRequest(BaseModel):
    """Request schema for creating a new vehicle"""

    placa: str = Field(..., min_length=6, max_length=6, description="License plate (ABC123)")
    numero_economico: str = Field(..., max_length=20, description="Fleet number")
    marca: str = Field(..., min_length=1, max_length=50, description="Vehicle brand")
    modelo: str = Field(..., min_length=1, max_length=50, description="Vehicle model")
    anno: int = Field(..., ge=1990, description="Year of manufacture")
    tipo_vehiculo: VehicleType = Field(..., description="Vehicle type")
    capacidad_carga_kg: float = Field(..., gt=0, le=100000, description="Load capacity in kg")
    numero_serie: str = Field(..., min_length=1, max_length=50, description="VIN number")
    estado_vehiculo: VehicleStatus = Field(..., description="Vehicle status")
    poliza_seguro: str = Field(..., min_length=1, max_length=50, description="Insurance policy")
    vigencia_seguro: date = Field(..., description="Insurance expiration date")
    ultima_verificacion: Optional[datetime] = Field(None, description="Last inspection date")
    kilometraje_actual: Optional[int] = Field(None, ge=0, description="Current odometer reading")
    tipo_combustible: Optional[FuelType] = Field(None, description="Fuel type")
    rendimiento_km_litro: Optional[float] = Field(None, gt=0, description="Fuel efficiency")
    gps_id: Optional[str] = Field(None, max_length=50, description="GPS tracker ID")
    base_operativa: Optional[str] = Field(None, max_length=100, description="Home base location")

    @field_validator("placa")
    @classmethod
    def validate_placa(cls, v: str) -> str:
        """Validate placa format"""
        if len(v) != 6:
            raise ValueError("Placa must be exactly 6 characters")
        if not v[:3].isalpha() or not v[3:].isdigit():
            raise ValueError("Placa format must be ABC123")
        return v.upper()

    @field_validator("ultima_verificacion")
    @classmethod
    def validate_ultima_verificacion(cls, v: Optional[datetime]) -> Optional[datetime]:
        """Validate last verification date is not in the future"""
        if v and v > datetime.utcnow():
            raise ValueError("Last verification date cannot be in the future")
        return v


class VehicleResponse(BaseModel):
    """Response schema for a vehicle"""

    id: str = Field(..., description="Unique identifier (UUID, 32 hex chars)")
    placa: str = Field(..., description="License plate")
    numero_economico: str = Field(..., description="Fleet number")
    marca: str = Field(..., description="Vehicle brand")
    modelo: str = Field(..., description="Vehicle model")
    anno: int = Field(..., description="Year of manufacture")
    tipo_vehiculo: VehicleType = Field(..., description="Vehicle type")
    capacidad_carga_kg: float = Field(..., description="Load capacity in kg")
    numero_serie: str = Field(..., description="VIN number")
    estado_vehiculo: VehicleStatus = Field(..., description="Vehicle status")
    poliza_seguro: str = Field(..., description="Insurance policy")
    vigencia_seguro: date = Field(..., description="Insurance expiration date")
    fecha_alta: datetime = Field(..., description="Date added to fleet")
    ultima_verificacion: Optional[datetime] = Field(None, description="Last inspection date")
    kilometraje_actual: Optional[int] = Field(None, description="Current odometer reading")
    tipo_combustible: Optional[FuelType] = Field(None, description="Fuel type")
    rendimiento_km_litro: Optional[float] = Field(None, description="Fuel efficiency")
    gps_id: Optional[str] = Field(None, description="GPS tracker ID")
    base_operativa: Optional[str] = Field(None, description="Home base location")

    class Config:
        """Pydantic config"""

        from_attributes = True


class VehicleUpdateRequest(BaseModel):
    """Request schema for updating a vehicle (all fields optional)"""

    placa: Optional[str] = Field(None, min_length=6, max_length=6, description="License plate")
    numero_economico: Optional[str] = Field(None, max_length=20, description="Fleet number")
    marca: Optional[str] = Field(None, min_length=1, max_length=50, description="Vehicle brand")
    modelo: Optional[str] = Field(None, min_length=1, max_length=50, description="Vehicle model")
    anno: Optional[int] = Field(None, ge=1990, description="Year of manufacture")
    tipo_vehiculo: Optional[VehicleType] = Field(None, description="Vehicle type")
    capacidad_carga_kg: Optional[float] = Field(None, gt=0, le=100000, description="Load capacity")
    numero_serie: Optional[str] = Field(None, min_length=1, max_length=50, description="VIN")
    estado_vehiculo: Optional[VehicleStatus] = Field(None, description="Vehicle status")
    poliza_seguro: Optional[str] = Field(None, min_length=1, max_length=50, description="Policy")
    vigencia_seguro: Optional[date] = Field(None, description="Insurance expiration")
    ultima_verificacion: Optional[datetime] = Field(None, description="Last inspection date")
    kilometraje_actual: Optional[int] = Field(None, ge=0, description="Current odometer")
    tipo_combustible: Optional[FuelType] = Field(None, description="Fuel type")
    rendimiento_km_litro: Optional[float] = Field(None, gt=0, description="Fuel efficiency")
    gps_id: Optional[str] = Field(None, max_length=50, description="GPS tracker ID")
    base_operativa: Optional[str] = Field(None, max_length=100, description="Home base")

    @field_validator("placa")
    @classmethod
    def validate_placa(cls, v: Optional[str]) -> Optional[str]:
        """Validate placa format when provided"""
        if v is not None:
            if len(v) != 6:
                raise ValueError("Placa must be exactly 6 characters")
            if not v[:3].isalpha() or not v[3:].isdigit():
                raise ValueError("Placa format must be ABC123")
            return v.upper()
        return v


T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response schema"""

    items: List[T] = Field(..., description="List of items")
    total: int = Field(..., ge=0, description="Total number of items")
    limit: int = Field(..., gt=0, description="Number of items per page")
    offset: int = Field(..., ge=0, description="Number of items skipped")

    class Config:
        """Pydantic config"""

        from_attributes = True
