"""MongoDB assignment document model"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field

from src.models.schemas import AssignmentStatus, DriverSnapshot, VehicleSnapshot


class AssignmentDocument(BaseModel):
    """MongoDB assignment document model"""

    id: str = Field(..., description="Unique identifier (UUID)")
    driver_id: str = Field(..., description="Driver ID (UUID)")
    vehicle_id: str = Field(..., description="Vehicle ID (UUID)")
    driver: DriverSnapshot = Field(..., description="Embedded driver snapshot")
    vehicle: VehicleSnapshot = Field(..., description="Embedded vehicle snapshot")
    start_date: datetime = Field(..., description="Assignment start date (ISO 8601 UTC)")
    end_date: datetime = Field(..., description="Assignment end date (ISO 8601 UTC)")
    status: AssignmentStatus = Field(default=AssignmentStatus.ACTIVE, description="Assignment status")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    class Config:
        """Pydantic config"""

        from_attributes = True
        arbitrary_types_allowed = True
