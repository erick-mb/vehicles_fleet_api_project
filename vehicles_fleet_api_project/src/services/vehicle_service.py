"""Vehicle service layer for business logic"""

from typing import List, Tuple, Dict, Any, Optional
from pymongo.errors import DuplicateKeyError
from bson import ObjectId

from src.repositories.vehicle_repository import VehicleRepository
from src.utils.errors import ValidationError, NotFoundError, DatabaseError
from src.utils.validators import (
    validate_placa,
    validate_numero_economico,
    validate_anno,
    validate_tipo_vehiculo,
    validate_estado_vehiculo,
    validate_capacidad_carga_kg,
    validate_vigencia_seguro,
)


class VehicleService:
    """Service layer for vehicle business logic"""

    def __init__(self):
        """Initialize service with repository"""
        self.repository = VehicleRepository()

    def _validate_vehicle_data(self, data: Dict[str, Any], full: bool = True) -> Dict[str, Any]:
        """
        Validate vehicle data using field validators.

        Args:
            data: Vehicle data to validate
            full: Whether to validate all required fields (True) or allow partial (False)

        Returns:
            dict: Validated data

        Raises:
            ValidationError: If any field is invalid
        """
        validated = {}
        errors = {}

        # Validate each provided field
        if "placa" in data:
            try:
                validated["placa"] = validate_placa(data["placa"])
            except ValidationError as e:
                errors["placa"] = e.detail

        if "numero_economico" in data:
            try:
                validated["numero_economico"] = validate_numero_economico(data["numero_economico"])
            except ValidationError as e:
                errors["numero_economico"] = e.detail

        if "anno" in data:
            try:
                validated["anno"] = validate_anno(data["anno"])
            except ValidationError as e:
                errors["anno"] = e.detail

        if "tipo_vehiculo" in data:
            try:
                validated["tipo_vehiculo"] = validate_tipo_vehiculo(data["tipo_vehiculo"])
            except ValidationError as e:
                errors["tipo_vehiculo"] = e.detail

        if "estado_vehiculo" in data:
            try:
                validated["estado_vehiculo"] = validate_estado_vehiculo(data["estado_vehiculo"])
            except ValidationError as e:
                errors["estado_vehiculo"] = e.detail

        if "capacidad_carga_kg" in data:
            try:
                validated["capacidad_carga_kg"] = validate_capacidad_carga_kg(data["capacidad_carga_kg"])
            except ValidationError as e:
                errors["capacidad_carga_kg"] = e.detail

        if "vigencia_seguro" in data:
            try:
                # Handle both date objects and strings
                fecha = data["vigencia_seguro"]
                if isinstance(fecha, str):
                    from datetime import date
                    fecha = date.fromisoformat(fecha)
                validated["vigencia_seguro"] = validate_vigencia_seguro(fecha)
                # Convert back to string for MongoDB storage
                validated["vigencia_seguro"] = str(validated["vigencia_seguro"])
            except ValidationError as e:
                errors["vigencia_seguro"] = e.detail
            except Exception:
                errors["vigencia_seguro"] = "Invalid date format"

        # Copy other fields without validation
        for key in data:
            if key not in validated and key not in errors:
                validated[key] = data[key]

        if errors:
            raise ValidationError(
                detail="Validation failed",
                extra_data=errors,
            )

        return validated

    def create_vehicle(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new vehicle with validation.

        Args:
            data: Vehicle data

        Returns:
            dict: Created vehicle response

        Raises:
            ValidationError: If validation fails or duplicate key
            DatabaseError: If database operation fails
        """
        try:
            validated = self._validate_vehicle_data(data)
            
            # Auto-set fecha_alta if not provided
            if "fecha_alta" not in validated:
                from datetime import datetime
                validated["fecha_alta"] = datetime.utcnow()
            
            # Insert into repository
            inserted_id = self.repository.create(validated)
            
            # Retrieve and return the created vehicle
            return self.get_vehicle(inserted_id)
        except ValidationError:
            raise
        except DuplicateKeyError as e:
            error_msg = str(e)
            if "placa" in error_msg:
                raise ValidationError(
                    detail="Vehicle with this placa already exists",
                    extra_data={"placa": "Duplicate license plate"},
                )
            elif "numero_economico" in error_msg:
                raise ValidationError(
                    detail="Vehicle with this numero_economico already exists",
                    extra_data={"numero_economico": "Duplicate fleet number"},
                )
            else:
                raise ValidationError(
                    detail="Vehicle with duplicate key already exists",
                    extra_data={"error": "Duplicate entry"},
                )
        except NotFoundError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to create vehicle: {str(e)}")

    def get_vehicle(self, vehicle_id: str) -> Dict[str, Any]:
        """
        Get vehicle by ID.

        Args:
            vehicle_id: Vehicle ID (string or ObjectId)

        Returns:
            dict: Vehicle data with id field

        Raises:
            NotFoundError: If vehicle not found
            ValidationError: If ID format is invalid
            DatabaseError: If database operation fails
        """
        try:
            vehicle = self.repository.find_by_id(vehicle_id)
            # Convert _id to id for response
            vehicle["id"] = str(vehicle.pop("_id", vehicle_id))
            return vehicle
        except NotFoundError:
            raise
        except ValueError as e:
            raise ValidationError(
                detail="Invalid vehicle ID format",
                extra_data={"id": str(e)},
            )
        except DatabaseError as e:
            # Check if it's an invalid format error and convert to ValidationError
            if "Invalid ObjectId format" in str(e):
                raise ValidationError(
                    detail="Invalid vehicle ID format",
                    extra_data={"id": vehicle_id},
                )
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to get vehicle: {str(e)}")

    def list_vehicles(
        self,
        limit: int = 10,
        offset: int = 0,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        List vehicles with pagination.

        Args:
            limit: Number of items per page
            offset: Number of items to skip

        Returns:
            tuple: (list of vehicles, total count)

        Raises:
            DatabaseError: If database operation fails
        """
        try:
            vehicles, total = self.repository.find_all(limit=limit, offset=offset)
            
            # Convert _id to id for all vehicles
            result = []
            for vehicle in vehicles:
                vehicle["id"] = str(vehicle.pop("_id", ""))
                result.append(vehicle)
            
            return result, total
        except Exception as e:
            raise DatabaseError(f"Failed to list vehicles: {str(e)}")

    def update_vehicle(
        self,
        vehicle_id: str,
        data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Update a vehicle with validation.

        Args:
            vehicle_id: Vehicle ID
            data: Fields to update

        Returns:
            dict: Updated vehicle

        Raises:
            ValidationError: If validation fails
            NotFoundError: If vehicle not found
            DatabaseError: If database operation fails
        """
        try:
            # Validate only the fields being updated
            validated = self._validate_vehicle_data(data, full=False)
            
            # Update in repository
            updated = self.repository.update(vehicle_id, validated)
            
            # Convert _id to id for response
            updated["id"] = str(updated.pop("_id", vehicle_id))
            return updated
        except ValidationError:
            raise
        except NotFoundError:
            raise
        except DuplicateKeyError as e:
            error_msg = str(e)
            if "placa" in error_msg:
                raise ValidationError(
                    detail="Vehicle with this placa already exists",
                    extra_data={"placa": "Duplicate license plate"},
                )
            elif "numero_economico" in error_msg:
                raise ValidationError(
                    detail="Vehicle with this numero_economico already exists",
                    extra_data={"numero_economico": "Duplicate fleet number"},
                )
            else:
                raise ValidationError(
                    detail="Vehicle with duplicate key already exists",
                    extra_data={"error": "Duplicate entry"},
                )
        except ValueError as e:
            raise ValidationError(
                detail="Invalid vehicle ID format",
                extra_data={"id": str(e)},
            )
        except DatabaseError as e:
            # Check if it's an invalid format error and convert to ValidationError
            if "Invalid ObjectId format" in str(e):
                raise ValidationError(
                    detail="Invalid vehicle ID format",
                    extra_data={"id": vehicle_id},
                )
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to update vehicle: {str(e)}")

    def delete_vehicle(self, vehicle_id: str) -> bool:
        """
        Delete a vehicle.

        Args:
            vehicle_id: Vehicle ID

        Returns:
            bool: True if deleted

        Raises:
            NotFoundError: If vehicle not found
            DatabaseError: If database operation fails
        """
        try:
            # Check if vehicle exists first - this also validates the ID format
            self.get_vehicle(vehicle_id)
            
            # Delete from repository
            return self.repository.delete(vehicle_id)
        except NotFoundError:
            raise
        except ValidationError:
            raise
        except ValueError as e:
            raise ValidationError(
                detail="Invalid vehicle ID format",
                extra_data={"id": str(e)},
            )
        except Exception as e:
            raise DatabaseError(f"Failed to delete vehicle: {str(e)}")
