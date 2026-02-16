#!/usr/bin/env python
"""Debug duplicate key error"""

from uuid import uuid4
from src.services.vehicle_service import VehicleService
from src.utils.errors import ValidationError

service = VehicleService()

# Create a valid payload
payload = {
    "placa": "ABC" + str(uuid4().int % 1000).zfill(3),
    "numero_economico": "VEH" + str(uuid4().int % 10000).zfill(4),
    "marca": "Toyota",
    "modelo": "Hilux",
    "anno": 2020,
    "tipo_vehiculo": "RIGID_TRUCK",
    "capacidad_carga_kg": 1500,
    "peso_vacio_kg": 2500,
    "numero_serie": "SER" + str(uuid4().int % 100000).zfill(5),
    "poliza_seguro": "POL" + str(uuid4().int % 100000).zfill(5),
    "estado_vehiculo": "ACTIVE",
    "vigencia_seguro": "2030-12-31"
}

print("\n=== First Creation ===")
result1 = service.create_vehicle(payload)
print(f"Created vehicle with ID: {result1.get('id')}")
print(f"Placa: {result1.get('placa')}")

print("\n=== Second Creation (with same placa) ===")
try:
    result2 = service.create_vehicle(payload)
    print(f"ERROR: Should have raised ValidationError, but got: {result2}")
except ValidationError as e:
    print(f"Caught ValidationError: {e.detail}")
    error_dict = e.to_dict()
    print(f"Error dict: {error_dict}")
    print(f"Extra data: {error_dict.get('extra_data')}")
    
    # Check what the route should see
    if isinstance(error_dict, dict) and "extra_data" in error_dict:
        extra = error_dict.get("extra_data", {})
        print(f"Has placa key: {'placa' in extra}")
        print(f"Has numero_economico key: {'numero_economico' in extra}")
        if any(key in extra for key in ["placa", "numero_economico"]):
            print("✓ Should return 409 Conflict")
        else:
            print("✗ Should return 400 Bad Request")
