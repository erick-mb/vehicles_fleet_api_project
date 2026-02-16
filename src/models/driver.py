"""MongoDB driver document model"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field

from src.models.schemas import DriverStatus


class DriverDocument(BaseModel):
    """MongoDB driver document model"""

    id: str = Field(..., description="Unique identifier (UUID)")
    name: str = Field(..., description="Driver full name")
    license_number: str = Field(..., description="License number (8-13 alphanumeric)")
    phone: str = Field(..., description="Phone number (10 digits)")
    license_expiration_date: str = Field(..., description="License expiration date (ISO 8601)")
    email: Optional[str] = Field(None, description="Email address")
    status: DriverStatus = Field(default=DriverStatus.INACTIVE, description="Driver status")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    class Config:
        """Pydantic config"""

        from_attributes = True
        arbitrary_types_allowed = True
