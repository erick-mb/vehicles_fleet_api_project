"""Vehicle repository for MongoDB CRUD operations"""

from typing import List, Tuple, Optional, Dict, Any
from bson import ObjectId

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
        """Create unique indexes on placa and numero_economico"""
        try:
            # Create unique index on placa
            self.vehicles_collection.create_index("placa", unique=True)
            # Create unique index on numero_economico
            self.vehicles_collection.create_index("numero_economico", unique=True)
        except Exception as e:
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    def _convert_objectid(self, id_value: Any) -> ObjectId:
        """Convert string or ObjectId to ObjectId"""
        if isinstance(id_value, ObjectId):
            return id_value
        try:
            return ObjectId(id_value)
        except Exception:
            raise ValueError(f"Invalid ObjectId format: {id_value}")

    def create(self, document: Dict[str, Any]) -> ObjectId:
        """
        Insert a new vehicle document.

        Args:
            document: Vehicle document data

        Returns:
            ObjectId: Inserted document ID

        Raises:
            DatabaseError: If insertion fails
        """
        from pymongo.errors import DuplicateKeyError
        
        try:
            result = self.vehicles_collection.insert_one(document)
            return result.inserted_id
        except DuplicateKeyError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to create vehicle: {str(e)}")

    def find_by_id(self, id_value: Any) -> Dict[str, Any]:
        """
        Find a vehicle by ID.

        Args:
            id_value: ObjectId or string representation

        Returns:
            dict: Vehicle document

        Raises:
            NotFoundError: If vehicle not found
        """
        try:
            object_id = self._convert_objectid(id_value)
            vehicle = self.vehicles_collection.find_one({"_id": object_id})
            
            if not vehicle:
                raise NotFoundError(
                    detail="Vehicle not found",
                    resource_id=str(object_id),
                )
            
            return vehicle
        except NotFoundError:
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

    def update(
        self,
        id_value: Any,
        update_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Update a vehicle document.

        Args:
            id_value: ObjectId or string representation
            update_data: Fields to update

        Returns:
            dict: Updated vehicle document

        Raises:
            NotFoundError: If vehicle not found
            DatabaseError: If update fails
        """
        from pymongo.errors import DuplicateKeyError
        
        try:
            object_id = self._convert_objectid(id_value)
            
            # Update and return new document
            updated = self.vehicles_collection.find_one_and_update(
                {"_id": object_id},
                {"$set": update_data},
                return_document=True,
            )
            
            if not updated:
                raise NotFoundError(
                    detail="Vehicle not found",
                    resource_id=str(object_id),
                )
            
            return updated
        except NotFoundError:
            raise
        except DuplicateKeyError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to update vehicle: {str(e)}")

    def delete(self, id_value: Any) -> bool:
        """
        Delete a vehicle document.

        Args:
            id_value: ObjectId or string representation

        Returns:
            bool: True if deleted, False if not found

        Raises:
            DatabaseError: If deletion fails
        """
        try:
            object_id = self._convert_objectid(id_value)
            result = self.vehicles_collection.delete_one({"_id": object_id})
            return result.deleted_count > 0
        except Exception as e:
            raise DatabaseError(f"Failed to delete vehicle: {str(e)}")
