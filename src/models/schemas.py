"""Vehicle data models and Pydantic schemas"""

from enum import Enum
from typing import Optional, Generic, TypeVar, List
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator
from bson import ObjectId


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
        """Validate placa format: 3 letters + 3 numbers"""
        if not v or len(v) != 6:
            raise ValueError("Placa must be exactly 6 characters")
        if not v[:3].isalpha() or not v[3:].isdigit():
            raise ValueError("Placa format must be ABC123 (3 letters + 3 numbers)")
        return v.upper()

    @field_validator("anno")
    @classmethod
    def validate_anno(cls, v: int) -> int:
        """Validate year is within acceptable range"""
        from datetime import datetime as dt

        current_year = dt.now().year
        if v < 1990 or v > current_year:
            raise ValueError(f"Year must be between 1990 and {current_year}")
        return v

    @field_validator("vigencia_seguro")
    @classmethod
    def validate_vigencia_seguro(cls, v: date) -> date:
        """Validate insurance expiration is in the future"""
        from datetime import date as d

        if v <= d.today():
            raise ValueError("Insurance expiration must be in the future")
        return v

    @field_validator("ultima_verificacion")
    @classmethod
    def validate_ultima_verificacion(cls, v: Optional[datetime]) -> Optional[datetime]:
        """Validate last verification date is not in the future"""
        if v and v > datetime.utcnow():
            raise ValueError("Last verification date cannot be in the future")
        return v


class VehicleResponse(BaseModel):
    """Response schema for a vehicle"""

    id: str = Field(..., description="MongoDB ObjectId as string")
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
