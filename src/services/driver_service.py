"""Driver service layer for business logic"""

from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime
from pymongo.errors import DuplicateKeyError

from src.repositories.driver_repository import DriverRepository
from src.utils.errors import ValidationError, NotFoundError, DatabaseError, ConflictError


class DriverService:
    """Service layer for driver business logic"""

    def __init__(self):
        """Initialize service with repository"""
        self.repository = DriverRepository()

    def create_driver(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new driver with validation.

        Args:
            data: Driver data

        Returns:
            dict: Created driver

        Raises:
            ValidationError: If validation fails
            DatabaseError: If database operation fails
        """
        try:
            # Validate required fields
            required = ["name", "license_number", "phone", "license_expiration_date"]
            for field in required:
                if field not in data or not data[field]:
                    raise ValidationError(f"Field '{field}' is required")

            # Validate name
            if len(data["name"]) > 100:
                raise ValidationError("Name must not exceed 100 characters")

            # Validate license_number
            license_number = data["license_number"]
            if len(license_number) < 8 or len(license_number) > 13:
                raise ValidationError("License number must be between 8 and 13 characters")
            if not license_number.isalnum():
                raise ValidationError("License number must be alphanumeric")
            
            # Convert to uppercase
            data["license_number"] = license_number.upper()

            # Validate phone
            phone = data["phone"]
            if not phone.isdigit() or len(phone) != 10:
                raise ValidationError("Phone must be exactly 10 digits")

            # Validate email if provided
            if "email" in data and data["email"]:
                import re
                pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
                if not re.match(pattern, data["email"]):
                    raise ValidationError("Invalid email format")

            # Set initial status to inactive
            data["status"] = "inactive"

            # Set timestamps
            now = datetime.utcnow()
            data["created_at"] = now
            data["updated_at"] = now

            # Create in repository
            driver_id = self.repository.create(data)

            # Return created driver
            return self.get_driver(driver_id)

        except (ValidationError, NotFoundError):
            raise
        except DuplicateKeyError as e:
            error_msg = str(e)
            if "license_number" in error_msg:
                raise ConflictError("A driver with this license number already exists")
            elif "phone" in error_msg:
                raise ConflictError("A driver with this phone number already exists")
            elif "email" in error_msg:
                raise ConflictError("A driver with this email already exists")
            else:
                raise ConflictError("Driver with duplicate key already exists")
        except Exception as e:
            raise DatabaseError(f"Failed to create driver: {str(e)}")

    def get_driver(self, driver_id: str) -> Dict[str, Any]:
        """
        Get driver by ID.

        Args:
            driver_id: Driver ID (UUID)

        Returns:
            dict: Driver data

        Raises:
            ValidationError: If ID format is invalid
            NotFoundError: If driver not found
        """
        try:
            driver = self.repository.find_by_id(driver_id)
            # Exclude MongoDB's _id field
            if "_id" in driver:
                del driver["_id"]
            # Convert datetime to ISO 8601 string
            if isinstance(driver.get("created_at"), datetime):
                driver["created_at"] = driver["created_at"].isoformat() + "Z"
            if isinstance(driver.get("updated_at"), datetime):
                driver["updated_at"] = driver["updated_at"].isoformat() + "Z"
            return driver
        except (ValidationError, NotFoundError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to get driver: {str(e)}")

    def list_drivers(self, limit: int = 10, offset: int = 0) -> Tuple[List[Dict[str, Any]], int]:
        """
        List drivers with pagination.

        Args:
            limit: Number of items per page
            offset: Number of items to skip

        Returns:
            tuple: (list of drivers, total count)

        Raises:
            DatabaseError: If database operation fails
        """
        try:
            drivers, total = self.repository.find_all(limit=limit, offset=offset)
            # Convert datetime fields to ISO 8601 strings and exclude _id
            for driver in drivers:
                if "_id" in driver:
                    del driver["_id"]
                if isinstance(driver.get("created_at"), datetime):
                    driver["created_at"] = driver["created_at"].isoformat() + "Z"
                if isinstance(driver.get("updated_at"), datetime):
                    driver["updated_at"] = driver["updated_at"].isoformat() + "Z"
            return drivers, total
        except Exception as e:
            raise DatabaseError(f"Failed to list drivers: {str(e)}")

    def update_driver(self, driver_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update a driver.

        Args:
            driver_id: Driver ID
            data: Fields to update

        Returns:
            dict: Updated driver

        Raises:
            ValidationError: If validation fails
            NotFoundError: If driver not found
        """
        try:
            # Verify driver exists
            self.get_driver(driver_id)

            # Validate provided fields
            if "status" in data:
                valid_statuses = ["active", "inactive", "suspended"]
                if data["status"] not in valid_statuses:
                    raise ValidationError("Invalid status value")

            if "license_number" in data:
                if len(data["license_number"]) < 8 or len(data["license_number"]) > 13:
                    raise ValidationError("License number must be between 8 and 13 characters")
                if not data["license_number"].isalnum():
                    raise ValidationError("License number must be alphanumeric")
                data["license_number"] = data["license_number"].upper()

            if "phone" in data:
                if not data["phone"].isdigit() or len(data["phone"]) != 10:
                    raise ValidationError("Phone must be exactly 10 digits")

            if "email" in data and data["email"]:
                import re
                pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
                if not re.match(pattern, data["email"]):
                    raise ValidationError("Invalid email format")

            # Update timestamp
            data["updated_at"] = datetime.utcnow()

            # Update in repository
            updated = self.repository.update(driver_id, data)

            # Exclude MongoDB's _id field
            if "_id" in updated:
                del updated["_id"]
            # Convert datetime to ISO 8601 string
            if isinstance(updated.get("created_at"), datetime):
                updated["created_at"] = updated["created_at"].isoformat() + "Z"
            if isinstance(updated.get("updated_at"), datetime):
                updated["updated_at"] = updated["updated_at"].isoformat() + "Z"

            return updated

        except (ValidationError, NotFoundError):
            raise
        except DuplicateKeyError as e:
            error_msg = str(e)
            if "license_number" in error_msg:
                raise ConflictError("A driver with this license number already exists")
            elif "phone" in error_msg:
                raise ConflictError("A driver with this phone number already exists")
            elif "email" in error_msg:
                raise ConflictError("A driver with this email already exists")
            else:
                raise ConflictError("Driver with duplicate key already exists")
        except Exception as e:
            raise DatabaseError(f"Failed to update driver: {str(e)}")

    def delete_driver(self, driver_id: str) -> bool:
        """
        Delete a driver.

        Args:
            driver_id: Driver ID

        Returns:
            bool: True if deleted, False if not found

        Raises:
            ValidationError: If ID format is invalid
            DatabaseError: If database operation fails
        """
        try:
            # Delete from repository (returns True if exists and deleted, False otherwise)
            return self.repository.delete(driver_id)

        except ValidationError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to delete driver: {str(e)}")
