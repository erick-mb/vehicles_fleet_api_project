"""Assignment repository for MongoDB CRUD operations"""

from typing import List, Tuple, Optional, Dict, Any
from uuid import uuid4

from src.utils.database import DatabaseConnection
from src.utils.errors import NotFoundError, DatabaseError, ValidationError


class AssignmentRepository:
    """Repository for assignment collection CRUD operations"""

    COLLECTION_NAME = "assignments"

    def __init__(self):
        """Initialize repository and ensure indexes"""
        self.assignments_collection = DatabaseConnection.get_collection(self.COLLECTION_NAME)
        self._ensure_indexes()

    def _ensure_indexes(self) -> None:
        """Create indexes on id, driver_id, vehicle_id"""
        try:
            self.assignments_collection.create_index("id", unique=True)
            self.assignments_collection.create_index("driver_id")
            self.assignments_collection.create_index("vehicle_id")
            self.assignments_collection.create_index("start_date")
            self.assignments_collection.create_index("end_date")
            self.assignments_collection.create_index("status")
        except Exception as e:
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    def create(self, document: Dict[str, Any]) -> str:
        """
        Insert a new assignment document.

        Args:
            document: Assignment document data

        Returns:
            str: Inserted document ID (UUID)

        Raises:
            DatabaseError: If insertion fails
        """
        try:
            # Auto-generate UUID if not provided
            if "id" not in document:
                document["id"] = uuid4().hex

            result = self.assignments_collection.insert_one(document)
            return document["id"]
        except Exception as e:
            raise DatabaseError(f"Failed to create assignment: {str(e)}")

    def find_by_id(self, id_value: str) -> Dict[str, Any]:
        """
        Find an assignment by ID.

        Args:
            id_value: UUID (32 hex chars)

        Returns:
            dict: Assignment document

        Raises:
            NotFoundError: If assignment not found
            ValidationError: If ID format is invalid
        """
        try:
            # Normalize to lowercase for case-insensitive matching
            id_value = id_value.lower()
            
            # Validate UUID format
            if not isinstance(id_value, str) or len(id_value) != 32:
                raise ValidationError(f"Invalid UUID format: {id_value}")
            if not all(c in "0123456789abcdef" for c in id_value):
                raise ValidationError(f"Invalid UUID format: {id_value}")

            assignment = self.assignments_collection.find_one({"id": id_value})

            if not assignment:
                raise NotFoundError(
                    detail="Assignment not found",
                    resource_id=id_value,
                )

            return assignment
        except (NotFoundError, ValidationError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to find assignment: {str(e)}")

    def find_all(
        self,
        limit: int = 10,
        offset: int = 0,
        query: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Find paginated list of assignments.

        Args:
            limit: Number of items per page
            offset: Number of items to skip
            query: Optional MongoDB query filter

        Returns:
            tuple: (list of assignments, total count)

        Raises:
            DatabaseError: If query fails
        """
        try:
            query = query or {}

            # Get total count
            total = self.assignments_collection.count_documents(query)

            # Get paginated results, ordered by start_date DESC
            assignments = list(
                self.assignments_collection.find(query)
                .sort("start_date", -1)
                .skip(offset)
                .limit(limit)
            )

            return assignments, total
        except Exception as e:
            raise DatabaseError(f"Failed to find assignments: {str(e)}")

    def find_overlapping(
        self,
        driver_id: str,
        vehicle_id: str,
        start_date: Any,
        end_date: Any,
        exclude_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Find overlapping assignments for same driver+vehicle.

        Args:
            driver_id: Driver ID
            vehicle_id: Vehicle ID
            start_date: Assignment start date
            end_date: Assignment end date
            exclude_id: Assignment ID to exclude (for updates)

        Returns:
            list: Overlapping assignments

        Raises:
            DatabaseError: If query fails
        """
        try:
            # Check for driver overlap (driver cannot have multiple assignments at same time)
            # AND check for vehicle overlap (vehicle cannot have multiple assignments at same time)
            query = {
                "$or": [
                    {
                        "driver_id": driver_id,
                        "status": "active",
                        "start_date": {"$lt": end_date},
                        "end_date": {"$gt": start_date},
                    },
                    {
                        "vehicle_id": vehicle_id,
                        "status": "active",
                        "start_date": {"$lt": end_date},
                        "end_date": {"$gt": start_date},
                    },
                ]
            }

            if exclude_id:
                query["id"] = {"$ne": exclude_id}

            return list(self.assignments_collection.find(query))
        except Exception as e:
            raise DatabaseError(f"Failed to find overlapping assignments: {str(e)}")

    def update(
        self,
        id_value: str,
        update_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Update an assignment document.

        Args:
            id_value: UUID (32 hex chars)
            update_data: Fields to update

        Returns:
            dict: Updated assignment document

        Raises:
            NotFoundError: If assignment not found
            ValidationError: If ID format is invalid
            DatabaseError: If update fails
        """
        try:
            # Validate UUID format
            if not isinstance(id_value, str) or len(id_value) != 32:
                raise ValidationError(f"Invalid UUID format: {id_value}")

            # Update and return new document
            updated = self.assignments_collection.find_one_and_update(
                {"id": id_value},
                {"$set": update_data},
                return_document=True,
            )

            if not updated:
                raise NotFoundError(
                    detail="Assignment not found",
                    resource_id=id_value,
                )

            return updated
        except (NotFoundError, ValidationError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to update assignment: {str(e)}")

    def delete(self, id_value: str) -> bool:
        """
        Delete an assignment document.

        Args:
            id_value: UUID (32 hex chars)

        Returns:
            bool: True if deleted, False if not found

        Raises:
            ValidationError: If ID format is invalid
            DatabaseError: If deletion fails
        """
        try:
            # Validate UUID format
            if not isinstance(id_value, str) or len(id_value) != 32:
                raise ValidationError(f"Invalid UUID format: {id_value}")

            result = self.assignments_collection.delete_one({"id": id_value})
            return result.deleted_count > 0
        except ValidationError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to delete assignment: {str(e)}")
