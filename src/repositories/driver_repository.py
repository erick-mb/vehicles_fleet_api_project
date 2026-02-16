"""Driver repository for MongoDB CRUD operations"""

from typing import List, Tuple, Optional, Dict, Any
from uuid import uuid4

from src.utils.database import DatabaseConnection
from src.utils.errors import NotFoundError, DatabaseError, ValidationError


class DriverRepository:
    """Repository for driver collection CRUD operations"""

    COLLECTION_NAME = "drivers"

    def __init__(self):
        """Initialize repository and ensure indexes"""
        self.drivers_collection = DatabaseConnection.get_collection(self.COLLECTION_NAME)
        self._ensure_indexes()

    def _ensure_indexes(self) -> None:
        """Create unique indexes on license_number, phone, and email"""
        try:
            self.drivers_collection.create_index("id", unique=True)
            self.drivers_collection.create_index("license_number", unique=True)
            self.drivers_collection.create_index("phone", unique=True)
            self.drivers_collection.create_index("email", unique=True, sparse=True)
        except Exception as e:
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    def create(self, document: Dict[str, Any]) -> str:
        """
        Insert a new driver document.

        Args:
            document: Driver document data

        Returns:
            str: Inserted document ID (UUID)

        Raises:
            DatabaseError: If insertion fails
        """
        from pymongo.errors import DuplicateKeyError

        try:
            # Auto-generate UUID if not provided
            if "id" not in document:
                document["id"] = uuid4().hex

            result = self.drivers_collection.insert_one(document)
            return document["id"]
        except DuplicateKeyError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to create driver: {str(e)}")

    def find_by_id(self, id_value: str) -> Dict[str, Any]:
        """
        Find a driver by ID.

        Args:
            id_value: UUID (32 hex chars)

        Returns:
            dict: Driver document

        Raises:
            NotFoundError: If driver not found
            ValidationError: If ID format is invalid
        """
        try:
            # Normalize UUID to lowercase for case-insensitive search
            id_value = id_value.lower()
            
            # Validate UUID format (32 hex chars)
            if not isinstance(id_value, str) or len(id_value) != 32:
                raise ValidationError(f"Invalid UUID format: {id_value}")
            if not all(c in "0123456789abcdef" for c in id_value):
                raise ValidationError(f"Invalid UUID format: {id_value}")

            driver = self.drivers_collection.find_one({"id": id_value})

            if not driver:
                raise NotFoundError(
                    detail="Driver not found",
                    resource_id=id_value,
                )

            return driver
        except (NotFoundError, ValidationError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to find driver: {str(e)}")

    def find_all(
        self,
        limit: int = 10,
        offset: int = 0,
        query: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Find paginated list of drivers.

        Args:
            limit: Number of items per page
            offset: Number of items to skip
            query: Optional MongoDB query filter

        Returns:
            tuple: (list of drivers, total count)

        Raises:
            DatabaseError: If query fails
        """
        try:
            query = query or {}

            # Get total count
            total = self.drivers_collection.count_documents(query)

            # Get paginated results, ordered by updated_at DESC
            drivers = list(
                self.drivers_collection.find(query)
                .sort("updated_at", -1)
                .skip(offset)
                .limit(limit)
            )

            return drivers, total
        except Exception as e:
            raise DatabaseError(f"Failed to find drivers: {str(e)}")

    def update(
        self,
        id_value: str,
        update_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Update a driver document.

        Args:
            id_value: UUID (32 hex chars)
            update_data: Fields to update

        Returns:
            dict: Updated driver document

        Raises:
            NotFoundError: If driver not found
            ValidationError: If ID format is invalid
            DatabaseError: If update fails
        """
        from pymongo.errors import DuplicateKeyError

        try:
            # Normalize UUID to lowercase for case-insensitive search
            id_value = id_value.lower()
            
            # Validate UUID format
            if not isinstance(id_value, str) or len(id_value) != 32:
                raise ValidationError(f"Invalid UUID format: {id_value}")
            if not all(c in "0123456789abcdef" for c in id_value):
                raise ValidationError(f"Invalid UUID format: {id_value}")

            # Update and return new document
            updated = self.drivers_collection.find_one_and_update(
                {"id": id_value},
                {"$set": update_data},
                return_document=True,
            )

            if not updated:
                raise NotFoundError(
                    detail="Driver not found",
                    resource_id=id_value,
                )

            return updated
        except (NotFoundError, ValidationError):
            raise
        except DuplicateKeyError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to update driver: {str(e)}")

    def delete(self, id_value: str) -> bool:
        """
        Delete a driver document.

        Args:
            id_value: UUID (32 hex chars)

        Returns:
            bool: True if deleted, False if not found

        Raises:
            ValidationError: If ID format is invalid
            DatabaseError: If deletion fails
        """
        try:
            # Normalize UUID to lowercase for case-insensitive search
            id_value = id_value.lower()
            
            # Validate UUID format
            if not isinstance(id_value, str) or len(id_value) != 32:
                raise ValidationError(f"Invalid UUID format: {id_value}")
            if not all(c in "0123456789abcdef" for c in id_value):
                raise ValidationError(f"Invalid UUID format: {id_value}")

            result = self.drivers_collection.delete_one({"id": id_value})
            return result.deleted_count > 0
        except ValidationError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to delete driver: {str(e)}")
