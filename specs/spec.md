# Specification: Vehicles Fleet API

## 1. Feature Overview
The Vehicles Fleet API is a RESTful service that enables a Mexican truck transportation company to manage its fleet inventory. The API provides complete CRUD operations on vehicle records, with validation for Mexican-specific attributes such as license plates (placa) and fleet numbers (numero_economico). The system must track vehicle status, maintenance history, insurance details, and operational metrics.

Target Users: Fleet managers, operations teams, and administrative staff.

## 2. User Stories

### User Story 1: View Complete Fleet Inventory
As a fleet manager, I want to retrieve all vehicles in the system with pagination support, so that I can monitor the complete fleet status without overwhelming the system.

Acceptance Criteria:
- GET /api/v1/vehicles returns paginated list of vehicles
- Default page size is 10 vehicles per page
- Supports limit and offset query parameters
- Returns total count of vehicles in response
- Returns 200 OK with vehicle array when successful
- Returns 400 Bad Request if limit or offset are invalid

### User Story 2: Retrieve Specific Vehicle Details
As a fleet manager, I want to retrieve detailed information about a specific vehicle by its ID, so that I can inspect vehicle attributes, maintenance records, and insurance status.

Acceptance Criteria:
- GET /api/v1/vehicles/{id} returns single vehicle document
- Returns 200 OK with complete vehicle object when found
- Returns 404 Not Found with error message when vehicle doesn't exist
- Returns 400 Bad Request if ID format is invalid (not valid MongoDB ObjectId)
- Response includes all required and optional vehicle attributes

### User Story 3: Register New Vehicle
As an operations manager, I want to add a new vehicle to the fleet system with complete details, so that new acquisitions are tracked from day one.

Acceptance Criteria:
- POST /api/v1/vehicles accepts JSON payload with vehicle details
- Returns 201 Created with newly created vehicle object
- Validates Mexican license plate format (6 alphanumeric characters)
- Validates numero_economico is unique across fleet
- Validates vehicle type against ENUM values
- Validates year is between 1990 and current year
- Validates capacidad_carga_kg is positive number
- fecha_alta is auto-set to current timestamp if not provided
- Returns 400 Bad Request with specific validation errors if validation fails
- Returns 500 Internal Server Error if database operation fails

### User Story 4: Update Existing Vehicle
As a fleet manager, I want to update vehicle attributes when status changes or maintenance occurs, so that records remain current and accurate.

Acceptance Criteria:
- PUT /api/v1/vehicles/{id} accepts JSON payload with updated fields
- Returns 200 OK with updated vehicle object
- Returns 404 Not Found if vehicle doesn't exist
- Returns 400 Bad Request if ID format is invalid
- Validates all provided fields (partial updates allowed)
- Returns 400 Bad Request with specific validation errors if validation fails
- Does not allow updating _id or fecha_alta fields
- Returns 500 Internal Server Error if database operation fails

### User Story 5: Remove Vehicle from System
As an administrator, I want to delete vehicle records from the system when vehicles are sold or retired, so that the fleet inventory stays clean and accurate.

Acceptance Criteria:
- DELETE /api/v1/vehicles/{id} removes vehicle from system
- Returns 204 No Content on successful deletion
- Returns 404 Not Found if vehicle doesn't exist
- Returns 400 Bad Request if ID format is invalid
- Deletion is permanent and cannot be undone
- Returns 500 Internal Server Error if database operation fails

### User Story 6: Health Check Service Status
As a monitoring system, I want to check if the API is operational and database is connected, so that I can verify service availability and diagnose connectivity issues.

Acceptance Criteria:
- GET /health returns current service status
- Returns 200 OK when all services operational (database connected)
- Returns 503 Service Unavailable when database unreachable
- Response includes status field with "healthy" or "unhealthy" value
- Response includes database_connection field with true/false
- Response includes timestamp in ISO-8601 format
- Response includes version field with API version

## 3. Functional Requirements

### 3.1 Vehicle CRUD Operations
- Create: POST /api/v1/vehicles creates new vehicle with auto-generated _id
- Read: GET /api/v1/vehicles and GET /api/v1/vehicles/{id} retrieve vehicles
- Update: PUT /api/v1/vehicles/{id} modifies existing vehicle
- Delete: DELETE /api/v1/vehicles/{id} removes vehicle

### 3.2 Data Validation
All required fields must be validated on create and update:
- placa: Must match Mexican license plate format (6 alphanumeric chars)
- numero_economico: Must be unique, max 20 characters
- marca: Required, max 50 characters
- modelo: Required, max 50 characters
- anno: Must be between 1990 and current year
- tipo_vehiculo: Must be one of [TRACTOR_TRUCK, RIGID_TRUCK, TRAILER, DOLLY]
- capacidad_carga_kg: Must be positive number greater than 0
- numero_serie: Required, max 50 characters
- estado_vehiculo: Must be one of [ACTIVE, IN_MAINTENANCE, OUT_OF_SERVICE]
- poliza_seguro: Required, max 50 characters
- vigencia_seguro: Must be valid date in future

### 3.3 Pagination
- GET /api/v1/vehicles supports limit and offset parameters
- Default limit: 10 vehicles
- Maximum limit: 100 vehicles
- Offset must be non-negative integer
- Response includes: items array, total count, limit, offset

### 3.4 Timestamps
- fecha_alta: Auto-set to current UTC timestamp on creation, immutable
- ultima_verificacion: Can be set and updated, optional initially
- All timestamps in ISO-8601 format

### 3.5 Error Response Format
All errors follow consistent JSON structure:
```json
{
  "detail": "Human-readable error message",
  "error_code": "ERROR_TYPE",
  "timestamp": "2025-01-28T10:30:00Z"
}
```

Validation error example:
```json
{
  "detail": "Validation failed",
  "error_code": "VALIDATION_ERROR",
  "errors": {
    "placa": "Invalid Mexican license plate format",
    "anno": "Year must be between 1990 and 2026"
  }
}
```

## 4. Non-Functional Requirements

### 4.1 Performance
- GET /api/v1/vehicles response time: < 200ms for 1000 vehicles with pagination
- POST /api/v1/vehicles response time: < 100ms
- Database indexes on placa and numero_economico for fast lookups
- Pagination limit prevents large dataset transfers

### 4.2 Security
- No sensitive data exposed in error messages
- Input validation prevents injection attacks
- API runs in Docker isolated network
- MongoDB connection requires authentication in production
- No credentials stored in code (use environment variables)

### 4.3 Reliability
- Database connection pooling for consistent performance
- Graceful degradation when MongoDB unavailable (503 response)
- Data persistence via Docker volumes (no data loss on restart)
- MongoDB replica set not required for this version

### 4.4 Scalability
- Stateless API design (can run multiple instances)
- Database indexes support future growth
- Pagination prevents memory overload
- Architecture supports adding more endpoints without redesign

## 5. Edge Cases and Error Scenarios

### 5.1 Invalid Input
- Empty JSON body on POST/PUT returns 400
- Non-numeric values for numeric fields returns 400
- Invalid ENUM values returns 400
- Duplicate numero_economico returns 400
- Invalid ObjectId format returns 400

### 5.2 Missing Resources
- Non-existent vehicle ID returns 404
- Accessing deleted vehicle returns 404

### 5.3 Database Unavailability
- MongoDB connection failure returns 503
- Health endpoint reflects unavailability

### 5.4 Validation Boundaries
- Year before 1990 returns 400
- Year in future returns 400
- Negative capacidad_carga_kg returns 400
- Past vigencia_seguro date returns 400
- placa with invalid characters returns 400

### 5.5 Pagination Edge Cases
- limit > 100 is capped to 100
- limit < 1 defaults to 10
- offset < 0 defaults to 0
- offset beyond total count returns empty array with correct total

## 6. Success Metrics
The feature is complete and successful when:
1. All 6 endpoints (5 vehicle endpoints + 1 health) are implemented
2. All user story acceptance criteria pass in integration tests
3. Data validation works for all required fields
4. Pagination functions correctly with edge cases handled
5. Error responses follow specified JSON format
6. Health endpoint correctly reports database connectivity
7. Test coverage exceeds 90%
8. Database persists data between container restarts
9. Application starts cleanly with docker-compose up
10. API documentation is auto-generated and accessible via /docs
