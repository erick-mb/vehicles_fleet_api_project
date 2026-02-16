---
name: backend-fastapi-mongodb
description: Backend API development standards for Fleet Management. Use for creating FastAPI endpoints, MongoDB operations, error handling, validation, and service logic.
---

# Backend Development Standards (FastAPI + MongoDB)

## Technology Stack
- **Framework:** FastAPI 0.104.1+
- **Database:** MongoDB with pymongo (NOT motor)
- **Python:** 3.11+
- **Async:** Built-in to FastAPI, used for I/O operations
- **Containerization:** Docker + Docker Compose

## Architecture Patterns

### Layered Architecture (Modular)
The codebase follows a strict 4-layer architecture for maximum clarity and testability:

```
HTTP Request
    ↓
Routes Layer (HTTP handling)
    ↓
Service Layer (Business logic)
    ↓
Repository Layer (Data access)
    ↓
MongoDB
```

**Why this pattern:**
- Each layer has a single responsibility
- Easy to test each layer independently
- Clear data flow (debuggable)
- Reusable components across endpoints

### ABC Pattern for Interfaces
Use Python's `ABC` (Abstract Base Class) for defining component contracts:
- Define interfaces with abstract methods in base classes
- Prevents code duplication
- Enforces consistent method signatures
- Example: `class BaseRepository(ABC)` forces all repos to implement `get()`, `create()`, etc.

### Step/Pipeline Composition
For complex operations, use a Pipeline pattern with Step objects:
- Each Step handles ONE transformation
- Steps are composable (reusable across pipelines)
- Clear ownership: which step handles which data
- Makes debugging trivial (know exactly which step failed)

---

## Naming Conventions

### Variables & Functions
- **Standard:** `snake_case` (all lowercase, underscores between words)
- **Examples:**
  ```python
  # Functions
  get_vehicle_by_id()
  create_driver()
  validate_license_plate()
  
  # Variables
  vehicle_id = "ABC1234"
  active_drivers = []
  trip_window_end = datetime.now()
  ```

### Classes & Types
- **Standard:** `PascalCase` (capitalize first letter of each word)
- **Examples:**
  ```python
  class VehicleRepository
  class DriverService
  class CreateVehicleRequest
  class VehicleNotFoundError
  ```

### Constants
- **Standard:** `SCREAMING_SNAKE_CASE`
- **Example:**
  ```python
  MAX_RETRIES = 5
  MONGODB_URL = "mongodb://localhost:27017"
  ```

---

## Code Style

### Self-Documenting Code
- **Code should be clear enough that it needs minimal comments**
- Use descriptive names instead of comments
- Exception: Complex business logic MAY have a 1-line explanation

**Good (self-explanatory):**
```python
def get_active_drivers(database) -> list[Driver]:
    return database.drivers.find({"status": "ACTIVE"})
```

**Bad (needs comment):**
```python
def get_drivers(db):
    # Get active drivers only
    return db.drivers.find({"status": "ACTIVE"})
```

### Docstrings & Comments
- **Minimal docstrings:** Only on public functions/classes
- **Format:** Google-style for modules, classes, functions
- **No over-documentation:** Code clarity > comments

**Example docstring:**
```python
def create_assignment(driver_id: str, vehicle_id: str) -> Assignment:
    """Create assignment linking driver to vehicle."""
    # No need for docstring parameter details if types are clear
```

### Type Hints
- **Mandatory** on all functions (parameters and return types)
- Use standard library types: `list[T]`, `dict[K, V]`, `Optional[T]`
- Import types from `typing` for complex scenarios

```python
from typing import Optional, Dict, List

def get_drivers(
    database_connection: MongoClient, 
    filters: Dict[str, Any] = None
) -> List[Driver]:
    ...
```

---

## API Design

### URL Patterns
- **Format:** `/api/v1/{resource}` or `/api/v1/{resource}/{id}`
- **Resource names:** Plural, lowercase (e.g., `/api/v1/vehicles`, not `/api/v1/vehicle`)
- **Examples:**
  ```
  GET    /api/v1/vehicles          # List all vehicles
  POST   /api/v1/vehicles          # Create vehicle
  GET    /api/v1/vehicles/{id}     # Get single vehicle
  PUT    /api/v1/vehicles/{id}     # Update vehicle
  DELETE /api/v1/vehicles/{id}     # Delete vehicle
  ```

### HTTP Status Codes
- **200 OK:** Successful GET, PUT (returns data)
- **201 Created:** Successful POST (returns created resource)
- **204 No Content:** Successful DELETE
- **400 Bad Request:** Validation failed (malformed request)
- **404 Not Found:** Resource doesn't exist
- **500 Internal Server Error:** Unhandled exception

### Response Format
All responses are JSON with consistent structure:

**Success (200, 201):**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "placa": "ABC1234",
  "estado_vehiculo": "ACTIVE"
}
```

**Paginated List (200):**
```json
{
  "items": [ { vehicle object }, ... ],
  "total": 45,
  "limit": 10,
  "offset": 0
}
```

**Error (4xx, 5xx):**
```json
{
  "detail": "Validation failed",
  "error_code": "VALIDATION_ERROR",
  "timestamp": "2025-01-28T10:30:00Z"
}
```

---

## Input Validation

### Pydantic Schemas
- All request inputs validated with Pydantic models
- Define separate schemas for requests (input) vs responses
- Validation happens automatically before business logic runs

```python
# Request schema (input)
class CreateVehicleRequest(BaseModel):
    placa: str
    numero_economico: str
    anno: int
    # Pydantic will raise validation error if types don't match

# Response schema (output)
class VehicleResponse(BaseModel):
    _id: str
    placa: str
    fecha_alta: datetime
```

### Custom Validators
- Use Pydantic validators for field-level validation
- If validation is complex, move it to the service layer

```python
class CreateVehicleRequest(BaseModel):
    placa: str
    
    @field_validator('placa')
    def validate_placa(cls, v):
        if not validate_mexican_license_plate(v):
            raise ValueError("Invalid Mexican license plate format")
        return v
```

---

## Error Handling

### Philosophy: Fail Early, Log Clearly
- **Catch errors early:** Validate data at entry point (route layer)
- **Log context:** Always include which function failed and why
- **Don't mask errors:** If something is wrong, let it fail (don't silently skip)

### Exception Strategy
- **Use built-in exceptions:** `ValueError`, `KeyError`, `TypeError`
- **Custom exceptions:** Only for domain-specific errors that need special handling
  ```python
  class VehicleNotFoundError(Exception):
      """Raised when vehicle doesn't exist in database"""
      pass
  ```
- **Don't over-customize:** A ValueError with good logging > custom exception

### Logging Standards
Every error message MUST include:
1. **Function name:** Which function failed
2. **Reason:** Why it failed
3. **Context:** What data was problematic

**Good error logging:**
```python
logger.error(f"VehicleRepository.get_vehicle() - Vehicle not found for ID: {vehicle_id}")
logger.error(f"CreateVehicleService.validate() - Invalid placa format: {placa}")
```

**Bad error logging:**
```python
logger.error("Error occurred")  # Too vague
logger.error("Vehicle not found")  # Missing context (which vehicle?)
```

### Capture vs Let Fail
**CAPTURE these errors (prevent downstream issues):**
- Data validation failures (dirty data)
- Database connection issues (retry)
- Missing required fields (return 400)
- Type mismatches (return 400)

**LET THESE ERRORS FAIL (they indicate bugs):**
- Unhandled exceptions in business logic (indicates code bug)
- Missing dependencies
- Configuration errors

---

## Database Access (MongoDB)

### PyMongo Over Motor
- Use synchronous `pymongo` NOT async `motor`
- FastAPI will handle async via thread pool for blocking DB calls
- Simpler to reason about, easier to debug

### Query Building
- Build queries as dictionaries (MongoDB native syntax)
- Validate query results before returning
- Use indexes on frequently filtered fields

```python
# Query building (clear)
query = {
    "estado_vehiculo": "ACTIVE",
    "fecha_alta": {"$gte": start_date}
}
vehicles = collection.find(query)

# NOT: Using string-based queries or unclear syntax
```

### Update/Upsert Logic
- Clear distinction between CREATE, UPDATE, REPLACE operations
- Validate data before update
- Use atomic operations when possible (`$inc`, `$set`, etc.)

```python
# Clear update pattern
def update_vehicle(vehicle_id: str, updates: Dict[str, Any]):
    # Validate updates first
    validate_vehicle_updates(updates)
    
    # Then update
    result = collection.update_one(
        {"_id": ObjectId(vehicle_id)},
        {"$set": updates}
    )
    return result
```

### Indexes
- Define indexes for all frequently filtered/sorted fields
- Example indexes for vehicles collection:
  ```python
  collection.create_index([("placa", 1)], unique=True)
  collection.create_index([("numero_economico", 1)], unique=True)
  collection.create_index([("estado_vehiculo", 1)])
  collection.create_index([("fecha_alta", -1)])
  ```

---

## Validation Layer

### Where to Validate
1. **Route layer:** Pydantic schemas catch type/required field errors
2. **Service layer:** Business logic validation (e.g., "placa must be unique")
3. **Repository layer:** Data consistency checks before persistence

### Validation Functions
- Create reusable validators in `utils/validators.py`
- Return clear error messages (not just True/False)

```python
def validate_mexican_license_plate(placa: str) -> tuple[bool, str]:
    """Validate Mexican license plate format.
    
    Returns: (is_valid, error_message)
    """
    if not isinstance(placa, str):
        return False, "placa must be a string"
    if len(placa) != 6:
        return False, "placa must be exactly 6 characters"
    # ... more validation
    return True, ""
```

---

## Service Layer (Business Logic)

### Responsibilities
- Implement business rules
- Orchestrate repository calls
- Handle data transformations
- Manage transactions (if needed)

### Pattern: Service methods do ONE thing
```python
class VehicleService:
    def create_vehicle(self, request: CreateVehicleRequest) -> Vehicle:
        """Create a new vehicle with validation."""
        # 1. Validate request
        is_valid, error = validate_vehicle_request(request)
        if not is_valid:
            raise ValueError(error)
        
        # 2. Check uniqueness
        existing = self.repository.get_by_placa(request.placa)
        if existing:
            raise ValueError(f"Vehicle with placa {request.placa} already exists")
        
        # 3. Create and return
        vehicle = self.repository.create(request)
        return vehicle
```

---

## Docker & Containerization

### Dockerfile Pattern
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables
- All configuration via environment variables (`.env` file)
- NEVER hardcode secrets or URLs
- Use sensible defaults for development

```python
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017/vehicles_fleet")
API_VERSION = os.getenv("API_VERSION", "1.0.0")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
```

### Health Check Endpoint
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database_connection": check_db_connection(),
        "timestamp": datetime.now().isoformat()
    }
```

---

## What I NEVER Do

❌ **Code Organization:**
- NEVER put multiple unrelated concerns in one function
- NEVER have functions longer than ~50 lines
- NEVER skip type hints
- NEVER duplicate code (refactor instead)

❌ **Error Handling:**
- NEVER silently catch all exceptions with bare `except:`
- NEVER use generic `Exception` when specific exceptions exist
- NEVER log without context (function name, what went wrong)
- NEVER return None from functions that should fail loudly

❌ **Database:**
- NEVER hardcode MongoDB connection strings
- NEVER use motor for blocking operations in FastAPI
- NEVER skip indexes on filtered fields
- NEVER update documents without validation

❌ **API Design:**
- NEVER return raw MongoDB documents (use response schemas)
- NEVER mix versioning (always /api/v1/)
- NEVER forget HTTP status codes (treat 200 === 201)
- NEVER expose internal error details to clients

❌ **Testing:**
- NEVER mock the database layer (use real data instead)
- NEVER test without assertions
- NEVER skip validation testing

---

## Development Workflow

1. **Define route** (what endpoint, what does it do?)
2. **Define schemas** (what input/output shapes?)
3. **Define service logic** (what's the business rule?)
4. **Define repository queries** (what data do we need?)
5. **Write tests** (does it work as expected?)
6. **Run locally** (`docker-compose up`)
7. **Test with actual data** (not mocks)

---

## File Organization Standards

**Backend structure:**
```
src/
├── main.py                  # FastAPI app init
├── config.py               # Environment config
├── models/                 # Pydantic schemas + MongoDB models
│   ├── schemas.py         # Request/response schemas
│   └── vehicle.py         # Vehicle-specific models
├── services/              # Business logic
│   └── vehicle_service.py
├── repositories/          # Data access
│   └── vehicle_repository.py
├── routes/                # HTTP endpoints
│   └── vehicles.py
└── utils/                 # Shared utilities
    ├── validators.py      # Input validation
    ├── errors.py         # Custom exceptions
    └── database.py       # MongoDB connection
```

Each file has a single responsibility, making it easy to locate code and reason about dependencies.
