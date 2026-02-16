"""Vehicle routes for Fleet API"""

from fastapi import APIRouter, Query, HTTPException, Path, status, Body
from typing import List

from src.models.schemas import VehicleResponse, VehicleCreateRequest, VehicleUpdateRequest, PaginatedResponse
from src.services.vehicle_service import VehicleService
from src.utils.errors import NotFoundError, ValidationError, DatabaseError


router = APIRouter(prefix="/api/v1", tags=["vehicles"])
service = VehicleService()


@router.get("/vehicles", response_model=PaginatedResponse[VehicleResponse])
def list_vehicles(
    limit: int = Query(10, ge=1, le=100, description="Number of items per page"),
    offset: int = Query(0, ge=0, description="Number of items to skip"),
) -> PaginatedResponse[VehicleResponse]:
    """
    List all vehicles with pagination support.
    
    Parameters:
    - limit: Number of items per page (default: 10, max: 100)
    - offset: Number of items to skip (default: 0)
    
    Returns:
    - Paginated list of vehicles with total count
    """
    try:
        # Cap limit at 100
        limit = min(limit, 100)
        
        vehicles, total = service.list_vehicles(limit=limit, offset=offset)
        
        return PaginatedResponse[VehicleResponse](
            items=vehicles,
            total=total,
            limit=limit,
            offset=offset,
        )
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list vehicles: {str(e)}")


@router.get("/vehicles/{vehicle_id}", response_model=VehicleResponse)
def retrieve_vehicle(
    vehicle_id: str = Path(..., description="Vehicle ID (UUID, 32 hex chars)"),
) -> VehicleResponse:
    """
    Retrieve a single vehicle by ID.
    
    Parameters:
    - vehicle_id: Vehicle ID (UUID, 32 hex chars)
    
    Returns:
    - Vehicle object with all fields
    
    Raises:
    - 404 Not Found: Vehicle not found
    - 400 Bad Request: Invalid UUID format
    """
    try:
        vehicle = service.get_vehicle(vehicle_id)
        return vehicle
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve vehicle: {str(e)}")


@router.post("/vehicles", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
def create_vehicle(vehicle_data: VehicleCreateRequest) -> VehicleResponse:
    """
    Create a new vehicle with full validation.
    
    Parameters:
    - vehicle_data: VehicleCreateRequest JSON payload
    
    Returns:
    - 201 Created with newly created vehicle object
    
    Raises:
    - 400 Bad Request: Validation error or duplicate key
    - 409 Conflict: Duplicate placa or numero_economico
    """
    try:
        vehicle = service.create_vehicle(vehicle_data.model_dump())
        return vehicle
    except ValidationError as e:
        # Check if this is a duplicate key error by checking the error message
        error_dict = e.to_dict()
        # The extra_data is spread into the response dict
        # So check for duplicate key field names directly in error_dict or in the detail message
        is_duplicate = (
            ("placa" in error_dict) or 
            ("numero_economico" in error_dict) or
            ("duplicate" in str(e.detail).lower())
        )
        if is_duplicate:
            raise HTTPException(status_code=409, detail=error_dict, headers={"X-Error-Code": "CONFLICT"})
        raise HTTPException(status_code=400, detail=error_dict, headers={"X-Error-Code": "VALIDATION_ERROR"})
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create vehicle: {str(e)}")


@router.put("/vehicles/{vehicle_id}", response_model=VehicleResponse)
def update_vehicle(
    vehicle_id: str = Path(..., description="Vehicle ID (ObjectId as string)"),
    vehicle_data: VehicleUpdateRequest = Body(default=VehicleUpdateRequest()),
) -> VehicleResponse:
    """
    Update a vehicle with partial update support.
    
    Parameters:
    - vehicle_id: Vehicle ID (MongoDB ObjectId as string)
    - vehicle_data: VehicleUpdateRequest JSON payload (all fields optional)
    
    Returns:
    - 200 OK with updated vehicle object
    
    Raises:
    - 404 Not Found: Vehicle not found
    - 400 Bad Request: Validation error or invalid ID format
    - 409 Conflict: Duplicate placa or numero_economico
    """
    try:
        # Get the request body as dict
        update_dict = vehicle_data.model_dump(exclude_unset=True)
        
        # Remove fields that cannot be updated
        update_dict.pop("id", None)
        update_dict.pop("fecha_alta", None)
        
        vehicle = service.update_vehicle(vehicle_id, update_dict)
        return vehicle
    except ValidationError as e:
        # Check if this is a duplicate key error
        error_dict = e.to_dict()
        is_duplicate = (
            ("placa" in error_dict) or 
            ("numero_economico" in error_dict) or
            ("duplicate" in str(e.detail).lower())
        )
        if is_duplicate:
            raise HTTPException(status_code=409, detail=error_dict, headers={"X-Error-Code": "CONFLICT"})
        raise HTTPException(status_code=400, detail=error_dict)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update vehicle: {str(e)}")

@router.delete("/vehicles/{vehicle_id}", status_code=204)
def delete_vehicle(
    vehicle_id: str = Path(..., description="Vehicle ID (ObjectId as string)"),
):
    """
    Delete a vehicle permanently from the system.
    
    Parameters:
    - vehicle_id: Vehicle ID (MongoDB ObjectId as string)
    
    Returns:
    - 204 No Content: Vehicle successfully deleted
    
    Raises:
    - 404 Not Found: Vehicle not found
    - 400 Bad Request: Invalid ObjectId format
    """
    try:
        service.delete_vehicle(vehicle_id)
        return None
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete vehicle: {str(e)}")