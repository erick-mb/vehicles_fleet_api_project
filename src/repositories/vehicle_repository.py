"""Vehicle repository for MongoDB CRUD operations"""

from typing import List, Tuple, Optional, Dict, Any
from uuid import uuid4

from src.utils.database import DatabaseConnection
from src.utils.errors import NotFoundError, DatabaseError


class VehicleRepository:
    """Repository for vehicle collection CRUD operations"""

    COLLECTION_NAME = "vehicles"

    def __init__(self):
        """Initialize repository and ensure indexes"""
        self.vehicles_collection = DatabaseConnection.get_collection(self.COLLECTION_NAME)
        self._ensure_indexes()

    def _ensure_indexes(self) -> None:
        """Create unique indexes on placa, numero_economico, and id"""
        try:
            # Create unique index on placa
            self.vehicles_collection.create_index("placa", unique=True)
            # Create unique index on numero_economico
            self.vehicles_collection.create_index("numero_economico", unique=True)
            # Create unique index on id (sparse to ignore null values)
            self.vehicles_collection.create_index("id", unique=True, sparse=True)
        except Exception as e:
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    def create(self, document: Dict[str, Any]) -> str:
        """
        Insert a new vehicle document.

        Args:
            document: Vehicle document data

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
            
            result = self.vehicles_collection.insert_one(document)
            return document["id"]
        except DuplicateKeyError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to create vehicle: {str(e)}")

    def find_by_id(self, id_value: str) -> Dict[str, Any]:
        """
        Find a vehicle by ID.

        Args:
            id_value: UUID (32 hex chars)

        Returns:
            dict: Vehicle document

        Raises:
            NotFoundError: If vehicle not found
        """
        from src.utils.errors import ValidationError
        
        try:
            # Normalize UUID to lowercase for case-insensitive search
            id_value = id_value.lower()
            
            # Validate UUID format (32 hex chars)
            if not isinstance(id_value, str) or len(id_value) != 32:
                raise ValidationError(f"Invalid UUID format: {id_value}")
            if not all(c in "0123456789abcdef" for c in id_value):
                raise ValidationError(f"Invalid UUID format: {id_value}")
            
            vehicle = self.vehicles_collection.find_one({"id": id_value})
            
            if not vehicle:
                raise NotFoundError(
                    detail="Vehicle not found",
                    resource_id=id_value,
                )
            
            return vehicle
        except (NotFoundError, ValidationError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to find vehicle: {str(e)}")

    def find_all(
        self,
        limit: int = 10,
        offset: int = 0,
        query: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Find paginated list of vehicles.

        Args:
            limit: Number of items per page
            offset: Number of items to skip
            query: Optional MongoDB query filter

        Returns:
            tuple: (list of vehicles, total count)

        Raises:
            DatabaseError: If query fails
        """
        try:
            query = query or {}
            
            # Get total count
            total = self.vehicles_collection.count_documents(query)
            
            # Get paginated results
            vehicles = list(
                self.vehicles_collection.find(query)
                .skip(offset)
                .limit(limit)
            )
            
            return vehicles, total
        except Exception as e:
            raise DatabaseError(f"Failed to find vehicles: {str(e)}")

    def find_by_filter(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Find all vehicles matching the query filter.

        Args:
            query: MongoDB query filter dictionary

        Returns:
            list: List of matching vehicle documents

        Raises:
            DatabaseError: If query fails
        """
        try:
            vehicles = list(self.vehicles_collection.find(query))
            return vehicles
        except Exception as e:
            raise DatabaseError(f"Failed to find vehicles by filter: {str(e)}")

    def update(
        self,
        id_value: str,
        update_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Update a vehicle document.

        Args:
            id_value: UUID (32 hex chars)
            update_data: Fields to update

        Returns:
            dict: Updated vehicle document

        Raises:
            NotFoundError: If vehicle not found
            DatabaseError: If update fails
        """
        from pymongo.errors import DuplicateKeyError
        from src.utils.errors import ValidationError
        
        try:
            # Normalize UUID to lowercase for case-insensitive search
            id_value = id_value.lower()
            
            # Validate UUID format
            if not isinstance(id_value, str) or len(id_value) != 32:
                raise ValidationError(f"Invalid UUID format: {id_value}")
            if not all(c in "0123456789abcdef" for c in id_value):
                raise ValidationError(f"Invalid UUID format: {id_value}")
            
            # Update and return new document
            updated = self.vehicles_collection.find_one_and_update(
                {"id": id_value},
                {"$set": update_data},
                return_document=True,
            )
            
            if not updated:
                raise NotFoundError(
                    detail="Vehicle not found",
                    resource_id=id_value,
                )
            
            return updated
        except (NotFoundError, ValidationError):
            raise
        except DuplicateKeyError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to update vehicle: {str(e)}")

    def delete(self, id_value: str) -> bool:
        """
        Delete a vehicle document.

        Args:
            id_value: UUID (32 hex chars)

        Returns:
            bool: True if deleted, False if not found

        Raises:
            DatabaseError: If deletion fails
        """
        from src.utils.errors import ValidationError
        
        try:
            # Normalize UUID to lowercase for case-insensitive search
            id_value = id_value.lower()
            
            # Validate UUID format
            if not isinstance(id_value, str) or len(id_value) != 32:
                raise ValidationError(f"Invalid UUID format: {id_value}")
            if not all(c in "0123456789abcdef" for c in id_value):
                raise ValidationError(f"Invalid UUID format: {id_value}")
            
            result = self.vehicles_collection.delete_one({"id": id_value})
            return result.deleted_count > 0
        except ValidationError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to delete vehicle: {str(e)}")
