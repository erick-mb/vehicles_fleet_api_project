# Data Model: Vehicles Fleet API

## 1. Vehicle Entity Definition

Collection: `vehicles`

### 1.1 Field Specifications

| Field | Type | Required | Unique | Description | Validation |
|-------|------|----------|--------|-------------|------------|
| id | String (UUID) | Yes | Yes | Unique identifier (32 hex chars, no hyphens) | Auto-generated UUID (uuid4 without hyphens) |
| placa | String | Yes | Yes | Mexican license plate | 6 alphanumeric chars, format: ABC123 |
| numero_economico | String | Yes | Yes | Internal fleet number | Max 20 chars, alphanumeric + hyphen |
| marca | String | Yes | No | Vehicle brand | Max 50 chars, non-empty |
| modelo | String | Yes | No | Vehicle model | Max 50 chars, non-empty |
| anno | Integer | Yes | No | Year of manufacture | 1990 ≤ anno ≤ current_year |
| tipo_vehiculo | String | Yes | No | Vehicle type | ENUM: TRACTOR_TRUCK, RIGID_TRUCK, TRAILER, DOLLY |
| capacidad_carga_kg | Float | Yes | No | Load capacity in kg | > 0, max 100000 |
| numero_serie | String | Yes | No | VIN (Vehicle ID Number) | Max 50 chars, non-empty |
| estado_vehiculo | String | Yes | No | Current vehicle status | ENUM: ACTIVE, IN_MAINTENANCE, OUT_OF_SERVICE |
| fecha_alta | DateTime | Yes | No | Date added to fleet | ISO-8601, auto-set on creation, immutable |
| ultima_verificacion | DateTime | No | No | Last inspection date | ISO-8601, optional, must be ≤ now |
| poliza_seguro | String | Yes | No | Insurance policy number | Max 50 chars, non-empty |
| vigencia_seguro | Date | Yes | No | Insurance expiration date | Must be > today |

### 1.2 Optional Fields (Bonus)

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| kilometraje_actual | Integer | Current odometer reading | ≥ 0 |
| tipo_combustible | String | ENUM: DIESEL, NATURAL_GAS, ELECTRIC | Valid ENUM |
| rendimiento_km_litro | Float | Fuel efficiency | > 0 |
| gps_id | String | GPS tracker identifier | Max 50 chars |
| base_operativa | String | Home base/terminal location | Max 100 chars |

### 1.3 Sample Document

```json
{
  "id": "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4",
  "placa": "XYZ9876",
  "numero_economico": "ECON-042",
  "marca": "Freightliner",
  "modelo": "Cascadia",
  "anno": 2021,
  "tipo_vehiculo": "TRACTOR_TRUCK",
  "capacidad_carga_kg": 28500.0,
  "numero_serie": "1FUJGHR55LDL89347",
  "estado_vehiculo": "ACTIVE",
  "fecha_alta": "2024-01-15T08:30:00Z",
  "ultima_verificacion": "2025-01-20T14:15:00Z",
  "poliza_seguro": "POL-2024-0042",
  "vigencia_seguro": "2025-12-31",
  "kilometraje_actual": 125450,
  "tipo_combustible": "DIESEL",
  "rendimiento_km_litro": 5.2,
  "gps_id": "GPS-042",
  "base_operativa": "Mexico City Terminal",
  "created_at": "2024-01-15T08:30:00Z",
  "updated_at": "2024-01-15T08:30:00Z"
}
```

## 2. Validation Rules

### 2.1 Field-Level Validation

**placa (Mexican License Plate)**
- Format: Exactly 6 characters (3 letters + 3 numbers)
- Pattern: `^[A-Z]{3}[0-9]{3}$`
- Unique constraint at database level
- Example: ABC123, XYZ987

**numero_economico (Fleet Number)**
- Max 20 characters
- Alphanumeric and hyphen allowed
- Unique constraint at database level
- Cannot be empty or whitespace-only

**marca, modelo, numero_serie**
- Max length: 50 characters
- Cannot be empty or whitespace-only
- Allows alphanumeric, spaces, and special characters

**anno (Year)**
- Integer between 1990 and current year (inclusive)
- Rejects future years
- Rejects years before 1990

**tipo_vehiculo (Vehicle Type)**
- Enum validation: Must be one of:
  - TRACTOR_TRUCK
  - RIGID_TRUCK
  - TRAILER
  - DOLLY
- Case-sensitive validation

**capacidad_carga_kg (Load Capacity)**
- Must be positive float (> 0)
- Maximum: 100000 kg
- Rejects zero and negative values

**estado_vehiculo (Vehicle Status)**
- Enum validation: Must be one of:
  - ACTIVE
  - IN_MAINTENANCE
  - OUT_OF_SERVICE
- Case-sensitive validation

**fecha_alta (Date Added)**
- Auto-set to current UTC timestamp on creation
- ISO-8601 format
- Cannot be manually set or updated after creation
- Must be ≤ current timestamp

**ultima_verificacion (Last Inspection)**
- Optional field
- ISO-8601 format when provided
- Must be ≤ current timestamp (cannot be future date)
- Can be null initially

**poliza_seguro (Insurance Policy)**
- Max 50 characters
- Cannot be empty
- Alphanumeric and special characters allowed

**vigencia_seguro (Insurance Expiration)**
- Must be valid date in future (> today)
- ISO-8601 format (YYYY-MM-DD)
- Rejects past dates

### 2.2 Cross-Field Validation
- numero_economico must be unique across entire collection
- placa must be unique across entire collection
- vigencia_seguro must be > current date (business rule: insurance must be active)

### 2.3 Create vs Update Validation
**Create (POST)**
- All required fields must be present
- All validations apply
- fecha_alta auto-generated (ignore if provided)

**Update (PUT)**
- Only provided fields are validated
- _id and fecha_alta cannot be updated
- Partial updates allowed
- Unique constraints still apply to updated values

## 3. Database Indexes

### 3.1 Index Definitions

| Index | Fields | Type | Purpose |
|-------|--------|------|---------|
| idx_placa | placa | Unique | Fast lookup by license plate, enforce uniqueness |
| idx_numero_economico | numero_economico | Unique | Fast lookup by fleet number, enforce uniqueness |
| idx_estado_vehiculo | estado_vehiculo | Standard | Filter vehicles by status (ACTIVE, IN_MAINTENANCE, etc.) |
| idx_fecha_alta | fecha_alta | Standard | Sort/filter by registration date |

### 3.2 Index Creation Queries
```javascript
db.vehicles.createIndex({ placa: 1 }, { unique: true })
db.vehicles.createIndex({ numero_economico: 1 }, { unique: true })
db.vehicles.createIndex({ estado_vehiculo: 1 })
db.vehicles.createIndex({ fecha_alta: 1 })
```

### 3.3 Index Performance Notes
- Unique indexes prevent duplicate placa and numero_economico
- estado_vehiculo index supports filtering by vehicle status
- fecha_alta index supports sorting by registration date
- Combined, these indexes support all query patterns in user stories

## 4. Collection Initialization

### 4.1 Collection Creation
```javascript
db.createCollection("vehicles")
```

### 4.2 Validator Schema (Optional MongoDB Schema Validation)
MongoDB can enforce schema at collection level:
- Type validation
- Required fields
- Enum constraints
- Numeric ranges

This is optional but recommended for data consistency.

## 5. Data Persistence

### 5.1 Docker Volume
- MongoDB data stored in named volume `mongodb_data`
- Volume mounted at `/data/db` in MongoDB container
- Persists across container restarts
- Survives `docker-compose down` (unless volume deleted explicitly)

### 5.2 Backup Strategy
- Data persists in Docker volume
- For production: implement MongoDB backup jobs
- For development: volume handles all persistence needs

## 6. Sample Data for Testing

### 6.1 Test Document 1: Active Tractor
```json
{
  "placa": "ABC1234",
  "numero_economico": "ECON-001",
  "marca": "Kenworth",
  "modelo": "T680",
  "anno": 2022,
  "tipo_vehiculo": "TRACTOR_TRUCK",
  "capacidad_carga_kg": 25000.0,
  "numero_serie": "VIN-001",
  "estado_vehiculo": "ACTIVE",
  "poliza_seguro": "POL-2024-001",
  "vigencia_seguro": "2025-12-31"
}
```

### 6.2 Test Document 2: Maintenance Trailer
```json
{
  "placa": "XYZ7890",
  "numero_economico": "ECON-042",
  "marca": "Fontaine",
  "modelo": "Dry Van",
  "anno": 2019,
  "tipo_vehiculo": "TRAILER",
  "capacidad_carga_kg": 20000.0,
  "numero_serie": "VIN-042",
  "estado_vehiculo": "IN_MAINTENANCE",
  "poliza_seguro": "POL-2024-042",
  "vigencia_seguro": "2025-06-30",
  "ultima_verificacion": "2025-01-20T10:00:00Z"
}
```

### 6.3 Test Document 3: Out of Service Rigid Truck
```json
{
  "placa": "DEF5678",
  "numero_economico": "ECON-015",
  "marca": "International",
  "modelo": "LT625",
  "anno": 2018,
  "tipo_vehiculo": "RIGID_TRUCK",
  "capacidad_carga_kg": 15000.0,
  "numero_serie": "VIN-015",
  "estado_vehiculo": "OUT_OF_SERVICE",
  "poliza_seguro": "POL-2024-015",
  "vigencia_seguro": "2025-03-15"
}
```

## 7. Immutable Fields Policy
- id: Never updatable (UUID, assigned at creation)
- fecha_alta: Auto-set on creation, never updatable (business rule)
- created_at: Auto-set on creation, never updatable
- updated_at: Auto-updated on every change, not directly mutable
- All other fields: Updatable via PUT endpoint

## 8. Null Field Policy
- Required fields: Never null
- Optional fields (ultima_verificacion, bonus fields): Can be null

---

## 9. Driver Entity Definition

Collection: `drivers`

### 9.1 Field Specifications

| Field | Type | Required | Unique | Description | Validation |
|-------|------|----------|--------|-------------|------------|
| id | String (UUID) | Yes | Yes | Unique identifier (32 hex chars) | Auto-generated UUID |
| name | String | Yes | No | Driver full name | Max 100 chars, non-empty |
| license_number | String | Yes | Yes | Driver license number | 8-13 alphanumeric, auto-converted UPPERCASE |
| phone | String | Yes | Yes | Contact phone number | Exactly 10 digits |
| license_expiration_date | String | Yes | No | License expiration date | ISO 8601 date format (YYYY-MM-DD) |
| email | String | No | Yes | Email address | Valid email format, optional, UNIQUE when provided |
| status | String | Yes | No | Driver status | ENUM: active, inactive, suspended (default: inactive) |
| created_at | DateTime | Yes | No | Creation timestamp | ISO 8601 UTC, auto-set |
| updated_at | DateTime | Yes | No | Last update timestamp | ISO 8601 UTC, auto-updated |

### 9.2 Status Values
- `active`: Driver is operational and can be assigned
- `inactive`: Driver is in training or not operational (default for new drivers)
- `suspended`: Driver is suspended (disciplinary action)

### 9.3 Field-Level Validation

**license_number**
- Length: 8-13 alphanumeric characters
- Auto-converted to UPPERCASE
- Unique constraint at database level
- Example: "DL123456"

**phone**
- Exactly 10 digits
- No special characters or letters
- Unique constraint at database level
- Example: "5691234567"

**license_expiration_date**
- ISO 8601 date format (YYYY-MM-DD)
- Can be in past (triggers automatic status→inactive)
- Must be provided in POST requests
- Example: "2026-12-31"

**email**
- Optional field
- Valid email format when provided
- Unique constraint at database level when provided
- Example: "juan@example.com"

### 9.4 Business Rules
- New drivers always start with status=`inactive` (training phase)
- If `license_expiration_date` is in past → status automatically becomes `inactive`
- If assigning driver to vehicle: driver must be `active` with valid (future) license
- Drivers cannot be deleted if they have active assignments
- Deletion is hard delete (no recovery)

### 9.5 Sample Document

```json
{
  "id": "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4",
  "name": "Juan García",
  "license_number": "DL123456",
  "phone": "5691234567",
  "license_expiration_date": "2026-12-31",
  "email": "juan@example.com",
  "status": "inactive",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

---

## 10. Assignment Entity Definition

Collection: `assignments`

### 10.1 Field Specifications

| Field | Type | Required | Unique | Description | Validation |
|-------|------|----------|--------|-------------|------------|
| id | String (UUID) | Yes | Yes | Unique identifier (32 hex chars) | Auto-generated UUID |
| driver_id | String (UUID) | Yes | No | Reference to driver | 32 hex chars, must exist, cannot change |
| vehicle_id | String (UUID) | Yes | No | Reference to vehicle | 32 hex chars, must exist, cannot change |
| driver | Object | Yes | No | Embedded driver snapshot | {name, license_number, email, status} |
| vehicle | Object | Yes | No | Embedded vehicle snapshot | {marca, modelo, tipo_vehiculo, estado_vehiculo} |
| start_date | DateTime | Yes | No | Assignment start time | ISO 8601 UTC |
| end_date | DateTime | Yes | No | Assignment end time | ISO 8601 UTC, defaults to start_date + 3 days if omitted |
| status | String | Yes | No | Assignment status | ENUM: active, completed, cancelled |
| created_at | DateTime | Yes | No | Creation timestamp | ISO 8601 UTC, auto-set |
| updated_at | DateTime | Yes | No | Last update timestamp | ISO 8601 UTC, auto-updated |

### 10.2 Status Values
- `active`: Assignment is in effect (start_date ≤ now < end_date OR end_date > now)
- `completed`: Assignment ended (end_date < now) - set automatically
- `cancelled`: Assignment was cancelled manually (via PUT)

### 10.3 Field-Level Validation

**start_date & end_date**
- ISO 8601 UTC format
- Duration: 1 day minimum, 15 days maximum
- Default if end_date omitted: start_date + 3 days
- Auto-adjust if start_date > end_date: end_date = start_date + 3 days
- Auto-complete if end_date < now: status = completed

**driver_id & vehicle_id**
- Both must exist in respective collections
- Both must have status=`active` at time of assignment creation
- driver: license_expiration_date must be ≥ assignment end_date
- Cannot change after creation (immutable)

**Embedded Documents**
- Driver snapshot: {name, license_number, email, status} (read-only, set at creation)
- Vehicle snapshot: {marca, modelo, tipo_vehiculo, estado_vehiculo} (read-only, set at creation)

### 10.4 Business Rules
1. **Duration Constraints**
   - Minimum: 1 day
   - Maximum: 15 days
   - Default: 3 days (if end_date not provided)

2. **Status Auto-Transitions**
   - If end_date < now → status = completed automatically
   - If start_date > end_date → recalculate end_date to start_date + 3 days

3. **License Validation**
   - driver.license_expiration_date must be ≥ assignment.end_date
   - Checked at creation time

4. **Simultaneous Assignment Prevention**
   - No two active assignments for same driver+vehicle can overlap
   - Overlapping: start_date1 < end_date2 AND start_date2 < end_date1

5. **Entity State Requirements**
   - Both driver and vehicle must be status=`active` at creation
   - Assignment can proceed even if status changes after creation (snapshot protects assignments)

6. **Immutability**
   - driver_id: Cannot change (use cancellation + new assignment instead)
   - vehicle_id: Cannot change (use cancellation + new assignment instead)

7. **Cancellation vs Deletion**
   - Preferred: Use PUT to set status=`cancelled`
   - Hard delete: Only allowed for assignments that never became active (pending status)
   - Active/completed/cancelled: Use PUT status=`cancelled` instead of DELETE

### 10.5 Sample Document

```json
{
  "id": "f1e2d3c4b5a6f1e2d3c4b5a6f1e2d3c4",
  "driver_id": "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4",
  "vehicle_id": "550e8400e29b41d4a716446655440000",
  "driver": {
    "name": "John Doe",
    "license_number": "ABC123456",
    "email": "john@example.com",
    "status": "active"
  },
  "vehicle": {
    "marca": "Toyota",
    "modelo": "Hilux",
    "tipo_vehiculo": "RIGID_TRUCK",
    "estado_vehiculo": "ACTIVE"
  },
  "start_date": "2024-01-15T10:00:00Z",
  "end_date": "2024-01-25T10:00:00Z",
  "status": "active",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
- Empty strings treated as invalid for text fields
