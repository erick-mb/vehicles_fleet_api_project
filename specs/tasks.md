# Tasks: Vehicles Fleet API - Implementation Breakdown

## Task Tracking Status Legend
- TODO: Not started
- IN_PROGRESS: Currently being worked on
- DONE: Completed and tested

## Phase 1: Setup and Infrastructure

### T001: Initialize Project Structure and Dependencies
Status: DONE

Description: Set up project repository, create directory structure, configure Python environment, and install dependencies.

Dependencies: None

Files Affected: 
- requirements.txt
- Dockerfile
- docker-compose.yml
- .env.example
- .gitignore
- src/__init__.py

Acceptance Criteria:
- Project runs with `docker-compose up` from clean state
- MongoDB container starts successfully
- FastAPI application starts on port 8000
- Health check endpoint exists and is reachable at GET /health (returns 503 initially)

### T002: Configure FastAPI Application and Database Connection
Status: DONE

Description: Create FastAPI app instance, configure environment variables, establish MongoDB connection pool, implement connection error handling.

Dependencies: T001

Files Affected:
- src/main.py
- src/config.py
- src/utils/database.py

Acceptance Criteria:
- FastAPI app initializes without errors
- MongoDB connection established on startup
- Connection pool working correctly
- Environment variables loaded from .env file
- Graceful shutdown of MongoDB connection on app shutdown

### T003: Implement Custom Error Handling and Response Format
Status: DONE

Description: Create custom exception classes and middleware for consistent error response formatting across all endpoints.

Dependencies: T002

Files Affected:
- src/utils/errors.py
- src/main.py (middleware configuration)

Acceptance Criteria:
- All errors return JSON with {detail, error_code, timestamp} format
- ValidationError returns 400 with field-level error details
- NotFoundError returns 404 with resource identifier
- DatabaseError returns 500 without sensitive information
- Middleware catches all unhandled exceptions

## Phase 2: Data Layer

### T004: Implement Vehicle Data Models and Schemas
Status: DONE

Description: Create Pydantic request/response schemas and MongoDB document models for vehicles with all field definitions.

Dependencies: T002

Files Affected:
- src/models/schemas.py
- src/models/vehicle.py

Acceptance Criteria:
- VehicleCreateRequest schema validates all required fields
- VehicleResponse schema includes all fields (required + optional)
- VehicleUpdateRequest schema allows partial updates
- PaginatedResponse schema for list endpoints
- All schemas have proper type hints and documentation
- Enums for tipo_vehiculo and estado_vehiculo defined

### T005: Implement Vehicle Repository Layer
Status: DONE

Description: Implement CRUD operations at database level using PyMongo. Handle MongoDB queries, index management, and low-level error handling.

Dependencies: T002, T004

Files Affected:
- src/repositories/vehicle_repository.py
- src/utils/database.py (connection utilities)

Acceptance Criteria:
- create(document) inserts vehicle and returns inserted_id
- find_by_id(id) returns single vehicle or raises NotFoundError
- find_all(limit, offset) returns paginated list with total count
- update(id, data) updates fields and returns updated document
- delete(id) removes document and returns True/False
- Unique indexes on placa and numero_economico enforced
- All queries handle MongoDB ObjectId conversion properly

### T006: Implement Vehicle Validators
Status: DONE

Description: Create validation functions for all vehicle fields according to data-model.md specifications.

Dependencies: T004

Files Affected:
- src/utils/validators.py

Acceptance Criteria:
- validate_placa() enforces 6-char alphanumeric format
- validate_numero_economico() checks uniqueness and format
- validate_anno() ensures 1990 <= year <= current_year
- validate_tipo_vehiculo() validates against ENUM values
- validate_estado_vehiculo() validates against ENUM values
- validate_capacidad_carga_kg() enforces positive numbers
- validate_vigencia_seguro() ensures future dates
- All validators raise ValidationError with descriptive messages
- Validators can be unit tested independently

## Phase 3: Business Logic Layer

### T007: Implement Vehicle Service Layer
Status: DONE

Description: Implement business logic for vehicle CRUD operations. Service layer validates input, calls repository, and handles errors.

Dependencies: T005, T006

Files Affected:
- src/services/vehicle_service.py

Acceptance Criteria:
- create_vehicle(data) validates all fields and creates vehicle
- get_vehicle(id) retrieves single vehicle with validation
- list_vehicles(limit, offset) returns paginated list
- update_vehicle(id, data) validates and updates vehicle
- delete_vehicle(id) removes vehicle
- Service never exposes database errors directly
- All validation errors include field-level details
- Handles duplicate numero_economico and placa errors gracefully

## Phase 4: API Routes

### T008: Implement GET /api/v1/vehicles (List Endpoint)
Status: DONE

Description: Create FastAPI route for listing all vehicles with pagination support.

Dependencies: T003, T007

Files Affected:
- src/routes/vehicles.py

Acceptance Criteria:
- Endpoint accessible at GET /api/v1/vehicles
- Accepts limit (default 10, max 100) and offset (default 0) query parameters
- Returns 200 OK with paginated response {items, total, limit, offset}
- Handles invalid limit/offset with 400 Bad Request
- Offset > total returns empty array with correct total
- Response schema matches VehicleResponse for each item
- Swagger documentation auto-generated and accurate

### T009: Implement GET /api/v1/vehicles/{id} (Retrieve Endpoint)
Status: DONE

Description: Create FastAPI route for retrieving single vehicle by ID.

Dependencies: T003, T007

Files Affected:
- src/routes/vehicles.py

Acceptance Criteria:
- Endpoint accessible at GET /api/v1/vehicles/{id}
- Returns 200 OK with vehicle object when found
- Returns 404 Not Found with error message when vehicle doesn't exist
- Returns 400 Bad Request for invalid ObjectId format
- Response schema matches VehicleResponse
- Error responses follow standard error format

### T010: Implement POST /api/v1/vehicles (Create Endpoint)
Status: DONE

Description: Create FastAPI route for creating new vehicles with full validation.

Dependencies: T003, T007

Files Affected:
- src/routes/vehicles.py

Acceptance Criteria:
- Endpoint accessible at POST /api/v1/vehicles
- Accepts VehicleCreateRequest JSON payload
- Returns 201 Created with newly created vehicle object (including _id)
- Returns 400 Bad Request with field-level errors if validation fails
- Validates all required fields before database insert
- Returns 400 if numero_economico or placa already exists
- fecha_alta auto-set to current UTC timestamp
- Response schema matches VehicleResponse

### T011: Implement PUT /api/v1/vehicles/{id} (Update Endpoint)
Status: DONE

Description: Create FastAPI route for updating existing vehicles with partial update support.

Dependencies: T003, T007

Files Affected:
- src/routes/vehicles.py

Acceptance Criteria:
- Endpoint accessible at PUT /api/v1/vehicles/{id}
- Accepts VehicleUpdateRequest JSON payload (partial updates allowed)
- Returns 200 OK with updated vehicle object
- Returns 404 Not Found if vehicle doesn't exist
- Returns 400 Bad Request for invalid ObjectId format
- Returns 400 if validation fails on any provided field
- Does not allow updating _id or fecha_alta
- Returns 400 if numero_economico or placa duplicated
- Response schema matches VehicleResponse

### T012: Implement DELETE /api/v1/vehicles/{id} (Delete Endpoint)
Status: DONE

Description: Create FastAPI route for deleting vehicles from the system.

Dependencies: T003, T007

Files Affected:
- src/routes/vehicles.py

Acceptance Criteria:
- Endpoint accessible at DELETE /api/v1/vehicles/{id}
- Returns 204 No Content on successful deletion
- Returns 404 Not Found if vehicle doesn't exist
- Returns 400 Bad Request for invalid ObjectId format
- Deletion is permanent (cannot be reversed)
- No response body on 204 response

### T013: Implement GET /health (Health Check Endpoint)
Status: DONE

Description: Create health check endpoint that reports API and database connectivity status.

Dependencies: T002, T003

Files Affected:
- src/routes/health.py

Acceptance Criteria:
- Endpoint accessible at GET /health
- Returns 200 OK with {status: "healthy", database_connection: true} when all services operational
- Returns 503 Service Unavailable with {status: "unhealthy", database_connection: false} when MongoDB unreachable
- Response includes timestamp in ISO-8601 format
- Response includes version field matching API version
- Tests MongoDB connectivity without external calls
- Response time < 100ms

## Phase 5: Testing

### T014: Write Unit Tests for Vehicle Service Layer
Status: DONE

Description: Implement unit tests for vehicle_service.py covering all CRUD operations and validation logic.

Dependencies: T007

Files Affected:
- tests/test_vehicle_service.py
- tests/conftest.py (fixtures)

Acceptance Criteria:
- Test create_vehicle with valid and invalid inputs ✅
- Test get_vehicle with existing and non-existent IDs ✅
- Test list_vehicles with various pagination parameters ✅
- Test update_vehicle with partial updates ✅
- Test delete_vehicle with existing and non-existent IDs ✅
- Test all validators independently ✅
- All tests pass ✅ (31/31)
- Services mocked with repository stubs ✅

### T015: Write Unit Tests for Vehicle Repository Layer
Status: TODO

Description: Implement unit tests for vehicle_repository.py covering all database operations.

Dependencies: T005

Files Affected:
- tests/test_vehicle_repository.py
- tests/conftest.py (fixtures)

Acceptance Criteria:
- Test create() inserts document correctly
- Test find_by_id() retrieves correct document
- Test find_all() returns paginated results
- Test update() modifies document correctly
- Test delete() removes document
- Test unique constraint on placa and numero_economico
- All tests use test MongoDB instance (via conftest fixture)
- All tests pass

### T016: Write Integration Tests for Vehicle API Endpoints
Status: TODO

Description: Implement integration tests for all 6 API endpoints using pytest and FastAPI TestClient.

Dependencies: T008-T013

Files Affected:
- tests/test_vehicle_routes.py
- tests/conftest.py (fixtures)

Acceptance Criteria:
- Test GET /api/v1/vehicles (list with pagination, edge cases)
- Test GET /api/v1/vehicles/{id} (found, not found, invalid id)
- Test POST /api/v1/vehicles (create valid, validation errors, duplicates)
- Test PUT /api/v1/vehicles/{id} (update, not found, validation)
- Test DELETE /api/v1/vehicles/{id} (delete, not found, invalid id)
- Test GET /health (healthy and unhealthy states)
- All requests and responses match contract specifications
- All tests use test MongoDB instance
- All tests pass

### T017: Achieve 90%+ Code Coverage
Status: TODO

Description: Run coverage analysis and add tests as needed to reach minimum 90% coverage across src/ directory.

Dependencies: T014, T015, T016

Files Affected:
- tests/ (all test files)

Acceptance Criteria:
- Code coverage report shows ≥90% overall
- Coverage report excludes __pycache__ and non-source files
- All critical paths covered by tests
- Coverage report generated with: `pytest --cov=src --cov-report=term-missing`
- Coverage report committed to repository

## Phase 6: Documentation and Quality

### T018: Create Comprehensive README.md
Status: TODO

Description: Document project setup, installation, usage, and development workflow.

Dependencies: All previous tasks

Files Affected:
- README.md

Acceptance Criteria:
- Includes project overview and purpose
- Step-by-step setup instructions
- `docker-compose up` command and expected output
- How to run tests and check coverage
- API documentation location (/docs)
- Example API requests and responses
- Troubleshooting section
- Contributing guidelines reference

### T019: Create OpenAPI Contract Specification
Status: TODO

Description: Document all API endpoints formally in OpenAPI 3.0 format.

Dependencies: T008-T013

Files Affected:
- specs/contracts/openapi.yaml

Acceptance Criteria:
- OpenAPI 3.0 specification format
- All 6 endpoints documented (GET, POST, PUT, DELETE /vehicles, GET /health)
- Request and response schemas defined
- HTTP status codes documented (200, 201, 204, 400, 404, 500, 503)
- Error response format documented
- Examples of requests and responses included
- Specification matches implemented API exactly

### T020: Document AI Interactions and Decisions
Status: TODO

Description: Create prompts-log.md documenting all AI interactions, prompts used, iterations, and decisions made during development.

Dependencies: All previous tasks

Files Affected:
- prompts-log.md

Acceptance Criteria:
- Log all AI-assisted development activities
- Include prompts given to AI tools
- Document AI-generated code iterations
- Explain any modifications made to AI output
- Justify technical decisions made
- Document any failed approaches and why they were rejected
- Show review gates and human decision points

## Summary Statistics
- Total Tasks: 20
- Infrastructure: 3 tasks (T001-T003)
- Data Layer: 3 tasks (T004-T006)
- Business Logic: 1 task (T007)
- API Routes: 6 tasks (T008-T013)
- Testing: 4 tasks (T014-T017)
- Documentation: 3 tasks (T018-T020)

## Task Dependency Chain
```
T001 → T002 → T003 ┐
                   ├→ T004 → T005 → T007 ┐
                   │                     ├→ T008-T013 → T016 → T017 → T018-T020
                   ├→ T006 ─────────────┘
                   └→ T013
```

## Recommended Execution Order
1. T001, T002, T003 (infrastructure setup - enables all others)
2. T004, T005, T006 (data layer - foundation for business logic)
3. T007 (business logic - core functionality)
4. T008-T013 (API routes - expose functionality)
5. T014, T015, T016 (tests - verify functionality)
6. T017 (coverage - quality gate)
7. T018, T019, T020 (documentation - record everything)
