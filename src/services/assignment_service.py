"""Assignment service layer for business logic"""

from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
from pymongo.errors import DuplicateKeyError

from src.repositories.assignment_repository import AssignmentRepository
from src.repositories.driver_repository import DriverRepository
from src.repositories.vehicle_repository import VehicleRepository
from src.utils.errors import ValidationError, NotFoundError, DatabaseError, ConflictError


class AssignmentService:
    """Service layer for assignment business logic"""

    def __init__(self):
        """Initialize service with repositories"""
        self.assignment_repo = AssignmentRepository()
        self.driver_repo = DriverRepository()
        self.vehicle_repo = VehicleRepository()

    def create_assignment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new assignment with validation.

        Args:
            data: Assignment data

        Returns:
            dict: Created assignment

        Raises:
            ValidationError: If validation fails
            NotFoundError: If driver or vehicle not found
            DatabaseError: If database operation fails
        """
        try:
            # Validate required fields
            required = ["driver_id", "vehicle_id", "start_date"]
            for field in required:
                if field not in data or not data[field]:
                    raise ValidationError(f"Field '{field}' is required")

            # Validate IDs format
            driver_id = data["driver_id"]
            vehicle_id = data["vehicle_id"]

            if not isinstance(driver_id, str) or len(driver_id) != 32:
                raise ValidationError("Invalid driver_id format")
            if not isinstance(vehicle_id, str) or len(vehicle_id) != 32:
                raise ValidationError("Invalid vehicle_id format")

            # Verify driver exists and is active
            driver = self.driver_repo.find_by_id(driver_id)
            if driver.get("status") != "active":
                raise ValidationError("Driver must be active")

            # Verify vehicle exists and is active
            vehicle = self.vehicle_repo.find_by_id(vehicle_id)
            if vehicle.get("estado_vehiculo") != "ACTIVE":
                raise ValidationError("Vehicle must be active")

            # Parse dates
            try:
                start_date = datetime.fromisoformat(data["start_date"].replace("Z", "+00:00"))
            except (ValueError, TypeError):
                raise ValidationError("Invalid start_date format (use ISO 8601)")

            # Default end_date to start_date + 3 days if not provided
            if "end_date" in data and data["end_date"]:
                try:
                    end_date = datetime.fromisoformat(data["end_date"].replace("Z", "+00:00"))
                except (ValueError, TypeError):
                    raise ValidationError("Invalid end_date format (use ISO 8601)")
            else:
                end_date = start_date + timedelta(days=3)

            # Validate duration and recalculate if necessary
            duration = (end_date - start_date).days
            if duration > 15:
                raise ValidationError("Assignment duration cannot exceed 15 days")
            if start_date > end_date:
                end_date = start_date + timedelta(days=3)

            # Validate license expiration
            license_expiration = datetime.fromisoformat(
                driver.get("license_expiration_date", "").replace("Z", "+00:00")
                if isinstance(driver.get("license_expiration_date"), str)
                else str(driver.get("license_expiration_date"))
            )
            if license_expiration < end_date:
                raise ValidationError("Driver license expires before assignment end date")

            # Check for overlapping assignments
            overlapping = self.assignment_repo.find_overlapping(
                driver_id, vehicle_id, start_date, end_date
            )
            if overlapping:
                raise ConflictError("Driver or vehicle is already assigned during this period")

            # Create embedded snapshots
            driver_snapshot = {
                "name": driver.get("name"),
                "license_number": driver.get("license_number"),
                "email": driver.get("email"),
                "status": driver.get("status"),
            }

            vehicle_snapshot = {
                "marca": vehicle.get("marca"),
                "modelo": vehicle.get("modelo"),
                "tipo_vehiculo": vehicle.get("tipo_vehiculo"),
                "estado_vehiculo": vehicle.get("estado_vehiculo"),
            }

            # Determine initial status (completed if end_date < now)
            now = datetime.utcnow()
            status = "completed" if end_date < now else "active"

            # Build document
            document = {
                "driver_id": driver_id,
                "vehicle_id": vehicle_id,
                "driver": driver_snapshot,
                "vehicle": vehicle_snapshot,
                "start_date": start_date,
                "end_date": end_date,
                "status": status,
                "created_at": now,
                "updated_at": now,
            }

            # Create in repository
            assignment_id = self.assignment_repo.create(document)

            # Return created assignment
            return self.get_assignment(assignment_id)

        except (ValidationError, NotFoundError, ConflictError):
            raise
        except DuplicateKeyError:
            raise ValidationError("Assignment with duplicate key already exists")
        except Exception as e:
            raise DatabaseError(f"Failed to create assignment: {str(e)}")

    def get_assignment(self, assignment_id: str) -> Dict[str, Any]:
        """
        Get assignment by ID.

        Args:
            assignment_id: Assignment ID (UUID)

        Returns:
            dict: Assignment data

        Raises:
            ValidationError: If ID format is invalid
            NotFoundError: If assignment not found
        """
        try:
            assignment = self.assignment_repo.find_by_id(assignment_id)
            # Convert datetime to ISO 8601 string
            self._convert_dates_to_iso(assignment)
            # Remove MongoDB _id field
            assignment.pop("_id", None)
            return assignment
        except (ValidationError, NotFoundError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to get assignment: {str(e)}")

    def list_assignments(
        self, limit: int = 10, offset: int = 0
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        List assignments with pagination.

        Args:
            limit: Number of items per page
            offset: Number of items to skip

        Returns:
            tuple: (list of assignments, total count)

        Raises:
            DatabaseError: If database operation fails
        """
        try:
            assignments, total = self.assignment_repo.find_all(limit=limit, offset=offset)
            # Convert datetime fields to ISO 8601 strings and remove _id
            for assignment in assignments:
                self._convert_dates_to_iso(assignment)
                assignment.pop("_id", None)
            return assignments, total
        except Exception as e:
            raise DatabaseError(f"Failed to list assignments: {str(e)}")

    def update_assignment(self, assignment_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update an assignment (typically status).

        Args:
            assignment_id: Assignment ID
            data: Fields to update

        Returns:
            dict: Updated assignment

        Raises:
            ValidationError: If validation fails
            NotFoundError: If assignment not found
        """
        try:
            # Verify assignment exists
            self.get_assignment(assignment_id)

            # Validate status if provided
            if "status" in data:
                valid_statuses = ["active", "completed", "cancelled"]
                if data["status"] not in valid_statuses:
                    raise ValidationError("Invalid status value")

            # Update timestamp
            data["updated_at"] = datetime.utcnow()

            # Update in repository
            updated = self.assignment_repo.update(assignment_id, data)

            # Convert datetime to ISO 8601 string and remove _id
            self._convert_dates_to_iso(updated)
            updated.pop("_id", None)

            return updated

        except (ValidationError, NotFoundError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to update assignment: {str(e)}")

    def delete_assignment(self, assignment_id: str) -> bool:
        """
        Delete an assignment.

        Args:
            assignment_id: Assignment ID

        Returns:
            bool: True if deleted

        Raises:
            ValidationError: If ID format is invalid
            NotFoundError: If assignment not found
        """
        try:
            # Verify assignment exists
            self.get_assignment(assignment_id)

            # Delete from repository
            return self.assignment_repo.delete(assignment_id)

        except (ValidationError, NotFoundError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to delete assignment: {str(e)}")

    @staticmethod
    def _convert_dates_to_iso(doc: Dict[str, Any]) -> None:
        """Convert datetime fields in document to ISO 8601 strings."""
        for field in ["created_at", "updated_at", "start_date", "end_date"]:
            if field in doc and isinstance(doc[field], datetime):
                doc[field] = doc[field].isoformat() + "Z"
