"""Test endpoints for T003 error handling verification"""

from fastapi import APIRouter, status
from pydantic import BaseModel, Field

from src.utils.errors import NotFoundError, ValidationError


router = APIRouter(prefix="/api/test", tags=["test"])


class VehicleRequest(BaseModel):
    """Vehicle request model"""

    name: str = Field(..., min_length=1)
    vin: str = Field(..., min_length=5)


class VehicleResponse(BaseModel):
    """Vehicle response model"""

    id: str
    name: str
    vin: str


@router.post("/vehicles", status_code=status.HTTP_201_CREATED, response_model=VehicleResponse)
async def create_vehicle(vehicle: VehicleRequest) -> VehicleResponse:
    """
    Create a new vehicle.

    This endpoint is used for T003 testing to verify validation error handling.
    """
    return VehicleResponse(id="vehicle_123", name=vehicle.name, vin=vehicle.vin)


@router.get("/vehicles/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle(vehicle_id: str) -> VehicleResponse:
    """
    Get a vehicle by ID.

    This endpoint is used for T003 testing to verify NotFoundError handling.
    """
    # List of IDs that should NOT be found
    invalid_ids = ["nonexistent", "invalid", "invalid-id-format", "507f1f77bcf86cd799439999"]
    
    if vehicle_id in invalid_ids:
        raise NotFoundError(
            detail="Vehicle not found",
            resource_id=vehicle_id,
        )

    return VehicleResponse(id=vehicle_id, name="Test Vehicle", vin="TEST12345")
