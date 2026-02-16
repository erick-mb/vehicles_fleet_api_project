"""Assignment routes for Fleet API"""

from fastapi import APIRouter, Query, HTTPException, Path, status, Response
from typing import List

from src.models.schemas import (
    AssignmentResponse,
    AssignmentCreateRequest,
    AssignmentUpdateRequest,
    PaginatedResponse,
)
from src.services.assignment_service import AssignmentService
from src.utils.errors import NotFoundError, ValidationError, DatabaseError, ConflictError

router = APIRouter(prefix="/api/v1", tags=["assignments"])
service = AssignmentService()


@router.post("/assignments", response_model=AssignmentResponse, status_code=status.HTTP_201_CREATED)
def create_assignment(assignment_data: AssignmentCreateRequest) -> AssignmentResponse:
    """
    Create a new assignment.

    Parameters:
    - assignment_data: AssignmentCreateRequest JSON payload

    Returns:
    - 201 Created with newly created assignment object

    Raises:
    - 400/422 Bad Request: Validation error
    - 404 Not Found: Driver or vehicle not found
    - 409 Conflict: Overlapping assignment
    - 500 Internal Server Error
    """
    try:
        assignment = service.create_assignment(assignment_data.model_dump(exclude_unset=True))
        return assignment
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=e.to_dict())
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.to_dict())
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create assignment: {str(e)}")


@router.get("/assignments", response_model=PaginatedResponse[AssignmentResponse])
def list_assignments(
    limit: int = Query(10, ge=1, le=100, description="Number of items per page"),
    offset: int = Query(0, ge=0, description="Number of items to skip"),
) -> PaginatedResponse[AssignmentResponse]:
    """
    List all assignments with pagination support.

    Parameters:
    - limit: Number of items per page (default: 10, max: 100)
    - offset: Number of items to skip (default: 0)

    Returns:
    - Paginated list of assignments with total count
    """
    try:
        limit = min(limit, 100)
        assignments, total = service.list_assignments(limit=limit, offset=offset)

        return PaginatedResponse[AssignmentResponse](
            items=assignments,
            total=total,
            limit=limit,
            offset=offset,
        )
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list assignments: {str(e)}")


@router.get("/assignments/{assignment_id}", response_model=AssignmentResponse)
def retrieve_assignment(
    assignment_id: str = Path(..., description="Assignment ID (UUID, 32 hex chars)"),
) -> AssignmentResponse:
    """
    Retrieve a single assignment by ID.

    Parameters:
    - assignment_id: Assignment ID (UUID, 32 hex chars)

    Returns:
    - Assignment object with all fields

    Raises:
    - 404 Not Found: Assignment not found
    - 400 Bad Request: Invalid UUID format
    """
    try:
        assignment = service.get_assignment(assignment_id)
        return assignment
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve assignment: {str(e)}")


@router.put("/assignments/{assignment_id}", response_model=AssignmentResponse)
def update_assignment(
    assignment_id: str = Path(..., description="Assignment ID (UUID)"),
    assignment_data: AssignmentUpdateRequest = None,
) -> AssignmentResponse:
    """
    Update an assignment (typically to cancel it).

    Parameters:
    - assignment_id: Assignment ID (UUID)
    - assignment_data: Partial assignment update data

    Returns:
    - Updated assignment object

    Raises:
    - 400 Bad Request: Validation error
    - 404 Not Found: Assignment not found
    """
    try:
        # Validate UUID format
        if not isinstance(assignment_id, str) or len(assignment_id) != 32:
            raise ValidationError(f"Invalid UUID format: {assignment_id}")
        if not all(c in "0123456789abcdef" for c in assignment_id.lower()):
            raise ValidationError(f"Invalid UUID format: {assignment_id}")
            
        if assignment_data is None:
            raise ValidationError("Request body is required")

        update_dict = assignment_data.model_dump(exclude_unset=True)
        if not update_dict:
            raise ValidationError("No fields provided for update")

        assignment = service.update_assignment(assignment_id, update_dict)
        return assignment
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update assignment: {str(e)}")


@router.delete("/assignments/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assignment(
    assignment_id: str = Path(..., description="Assignment ID (UUID)"),
) -> None:
    """
    Delete an assignment (hard delete).

    Parameters:
    - assignment_id: Assignment ID (UUID)

    Returns:
    - 204 No Content

    Raises:
    - 404 Not Found: Assignment not found
    - 400 Bad Request: Invalid UUID format
    """
    try:
        success = service.delete_assignment(assignment_id)
        if not success:
            raise NotFoundError(detail="Assignment not found", resource_id=assignment_id)

        return
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
    except DatabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete assignment: {str(e)}")
