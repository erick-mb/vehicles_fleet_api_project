"""MongoDB vehicle document model"""

from typing import Optional
from datetime import datetime, date
from pydantic import BaseModel, Field

from src.models.schemas import VehicleType, VehicleStatus, FuelType


class VehicleDocument(BaseModel):
    """MongoDB vehicle document model"""

    id: str = Field(..., description="Unique identifier (UUID)")
    placa: str = Field(..., description="License plate")
    numero_economico: str = Field(..., description="Fleet number")
    marca: str = Field(..., description="Vehicle brand")
    modelo: str = Field(..., description="Vehicle model")
    anno: int = Field(..., description="Year of manufacture")
    tipo_vehiculo: VehicleType = Field(..., description="Vehicle type")
    capacidad_carga_kg: float = Field(..., description="Load capacity in kg")
    numero_serie: str = Field(..., description="VIN number")
    estado_vehiculo: VehicleStatus = Field(..., description="Vehicle status")
    poliza_seguro: str = Field(..., description="Insurance policy number")
    vigencia_seguro: date = Field(..., description="Insurance expiration date")
    fecha_alta: datetime = Field(default_factory=datetime.utcnow, description="Date added to fleet")
    ultima_verificacion: Optional[datetime] = Field(None, description="Last inspection date")
    kilometraje_actual: Optional[int] = Field(None, description="Current odometer reading")
    tipo_combustible: Optional[FuelType] = Field(None, description="Fuel type")
    rendimiento_km_litro: Optional[float] = Field(None, description="Fuel efficiency")
    gps_id: Optional[str] = Field(None, description="GPS tracker identifier")
    base_operativa: Optional[str] = Field(None, description="Home base location")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    class Config:
        """Pydantic config"""

        from_attributes = True
        arbitrary_types_allowed = True
