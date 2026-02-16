"""Driver routes for Fleet API"""

from fastapi import APIRouter, Query, HTTPException, Path, status
from typing import List

from src.models.schemas import (
    DriverResponse,
    DriverCreateRequest,
    DriverUpdateRequest,
    PaginatedResponse,
)
from src.services.driver_service import DriverService
from src.utils.errors import NotFoundError, ValidationError, DatabaseError, ConflictError

router = APIRouter(prefix="/api/v1", tags=["drivers"])
service = DriverService()


@router.post("/drivers", response_model=DriverResponse, status_code=status.HTTP_201_CREATED)
def create_driver(driver_data: DriverCreateRequest) -> DriverResponse:
    """
    Create a new driver.

    Parameters:
    - driver_data: DriverCreateRequest JSON payload

    Returns:
    - 201 Created with newly created driver object

    Raises:
    - 400 Bad Request: Validation error
    - 409 Conflict: Duplicate key error
    - 500 Internal Server Error
    """
    try:
        driver = service.create_driver(driver_data.model_dump(exclude_unset=True))
        return driver
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create driver: {str(e)}")


@router.get("/drivers", response_model=PaginatedResponse[DriverResponse])
def list_drivers(
    limit: int = Query(10, ge=1, le=100, description="Number of items per page"),
    offset: int = Query(0, ge=0, description="Number of items to skip"),
) -> PaginatedResponse[DriverResponse]:
    """
    List all drivers with pagination support.

    Parameters:
    - limit: Number of items per page (default: 10, max: 100)
    - offset: Number of items to skip (default: 0)

    Returns:
    - Paginated list of drivers with total count
    """
    try:
        limit = min(limit, 100)
        drivers, total = service.list_drivers(limit=limit, offset=offset)

        return PaginatedResponse[DriverResponse](
            items=drivers,
            total=total,
            limit=limit,
            offset=offset,
        )
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list drivers: {str(e)}")


@router.get("/drivers/{driver_id}", response_model=DriverResponse)
def retrieve_driver(
    driver_id: str = Path(..., description="Driver ID (UUID, 32 hex chars)"),
) -> DriverResponse:
    """
    Retrieve a single driver by ID.

    Parameters:
    - driver_id: Driver ID (UUID, 32 hex chars)

    Returns:
    - Driver object with all fields

    Raises:
    - 404 Not Found: Driver not found
    - 400 Bad Request: Invalid UUID format
    """
    try:
        driver = service.get_driver(driver_id)
        return driver
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve driver: {str(e)}")


@router.put("/drivers/{driver_id}", response_model=DriverResponse)
def update_driver(
    driver_id: str = Path(..., description="Driver ID (UUID)"),
    driver_data: DriverUpdateRequest = None,
) -> DriverResponse:
    """
    Update a driver.

    Parameters:
    - driver_id: Driver ID (UUID)
    - driver_data: Partial driver update data

    Returns:
    - Updated driver object

    Raises:
    - 400 Bad Request: Validation error
    - 404 Not Found: Driver not found
    - 409 Conflict: Duplicate key error
    """
    try:
        if driver_data is None:
            raise ValidationError("Request body is required")

        update_dict = driver_data.model_dump(exclude_unset=True)
        if not update_dict:
            raise ValidationError("No fields provided for update")

        driver = service.update_driver(driver_id, update_dict)
        return driver
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update driver: {str(e)}")


@router.delete("/drivers/{driver_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_driver(
    driver_id: str = Path(..., description="Driver ID (UUID)"),
) -> None:
    """
    Delete a driver.

    Parameters:
    - driver_id: Driver ID (UUID)

    Returns:
    - 204 No Content (empty response)

    Raises:
    - 404 Not Found: Driver not found
    - 400 Bad Request: Invalid UUID format
    """
    try:
        success = service.delete_driver(driver_id)
        if not success:
            raise NotFoundError(detail="Driver not found", resource_id=driver_id)

    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete driver: {str(e)}")
