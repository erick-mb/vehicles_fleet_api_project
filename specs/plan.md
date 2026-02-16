# Plan: Vehicles Fleet API - Technical Implementation

## 1. Technical Context
- Language: Python 3.11+
- Framework: FastAPI (async web framework with automatic OpenAPI docs)
- Database: MongoDB (local instance via Docker)
- ODM: PyMongo (direct MongoDB driver)
- Testing: pytest + pytest-cov
- Containerization: Docker + Docker Compose

## 2. Architecture Design

### 2.1 Layered Architecture
```
FastAPI Routes Layer
        ↓
    Service Layer (Business Logic)
        ↓
    Repository Layer (Database)
        ↓
    PyMongo/MongoDB
```

### 2.2 Component Breakdown
- Routes: FastAPI routers handling HTTP requests/responses
- Services: Core business logic, validation, error handling
- Repository: MongoDB CRUD operations, query building
- Models: Pydantic schemas (request/response) + MongoDB document models
- Utils: Shared functions (validators, error handlers, database connection)

### 2.3 Data Flow
1. HTTP request arrives at FastAPI route
2. Route validates request with Pydantic schema
3. Route calls service layer function
4. Service applies business logic and validation
5. Service calls repository for database operation
6. Repository returns data or raises exception
7. Service handles error or returns result
8. Route returns HTTP response with status code

## 3. Directory Structure (Updated for Day 3 - Skills + Frontend)

⚠️ **Note:** Existing tests in backend/tests/ must maintain import paths after migration.

```
project-root/
├── skills/                     (NEW - AI Skill Files)
│   ├── backend-skill.md        (Backend development patterns)
│   ├── frontend-skill.md       (Frontend vanilla HTML/CSS/JS patterns)
│   └── qa-skill.md             (Testing standards and patterns)
│
├── interviews/                 (NEW - Interview Transcripts)
│   ├── interview-backend.md    (Backend engineer interview)
│   ├── interview-frontend.md   (Frontend engineer interview)
│   └── interview-qa.md         (QA engineer interview)
│
├── specs/                      (EXISTING - Day 1-2 Documentation)
│   ├── constitution.md
│   ├── spec.md
│   ├── plan.md
│   ├── data-model.md
│   ├── tasks.md
│   └── contracts/
│       └── openapi.yaml
├── src/
│   ├── __init__.py
│   ├── main.py                 (FastAPI app initialization)
│   ├── config.py               (environment variables, settings)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py          (Pydantic request/response schemas)
│   │   └── vehicle.py          (MongoDB vehicle document model)
│   ├── services/
│   │   ├── __init__.py
│   │   └── vehicle_service.py  (business logic)
│   ├── repositories/
│   │   ├── __init__.py
│   │   └── vehicle_repository.py (MongoDB operations)
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py           (health check endpoint)
│   │   └── vehicles.py         (vehicle CRUD endpoints)
│   └── utils/
│       ├── __init__.py
│       ├── validators.py       (field validation functions)
│       ├── errors.py           (custom exceptions)
│       └── database.py         (MongoDB connection)
├── tests/
│   ├── __init__.py
│   ├── conftest.py             (pytest fixtures)
│   ├── test_vehicle_service.py (unit tests)
│   ├── test_vehicle_repository.py (unit tests)
│   └── test_vehicle_routes.py  (integration tests)
├── frontend/                   (NEW - Day 3 Admin Interface)
│   ├── index.html              (Dashboard page)
│   ├── vehicles.html           (Vehicles CRUD page)
│   ├── drivers.html            (Drivers CRUD page)
│   ├── assignments.html        (Assignments CRUD page)
│   ├── css/
│   │   ├── main.css            (Global styles)
│   │   ├── components.css      (Component styles)
│   │   └── pages/              (Page-specific styles)
│   └── js/
│       ├── main.js             (App utilities)
│       ├── api-client.js       (Fetch API wrapper)
│       ├── components/         (Reusable components)
│       └── pages/              (Page-specific logic)
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── README.md
├── prompts-log.md
├── skill-adherence-report.md   (NEW - Self-evaluation)
└── .gitignore

```

## 4. API Contracts (OpenAPI Specification)

### 4.1 Request/Response Schemas

#### Vehicle Create Request
```json
{
  "placa": "ABC1234",
  "numero_economico": "ECON-001",
  "marca": "Kenworth",
  "modelo": "T680",
  "anno": 2022,
  "tipo_vehiculo": "TRACTOR_TRUCK",
  "capacidad_carga_kg": 25000.0,
  "numero_serie": "VIN123456789",
  "estado_vehiculo": "ACTIVE",
  "poliza_seguro": "POL-2024-001",
  "vigencia_seguro": "2025-12-31"
}
```

#### Vehicle Response
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "placa": "ABC1234",
  "numero_economico": "ECON-001",
  "marca": "Kenworth",
  "modelo": "T680",
  "anno": 2022,
  "tipo_vehiculo": "TRACTOR_TRUCK",
  "capacidad_carga_kg": 25000.0,
  "numero_serie": "VIN123456789",
  "estado_vehiculo": "ACTIVE",
  "fecha_alta": "2025-01-28T10:30:00Z",
  "ultima_verificacion": null,
  "poliza_seguro": "POL-2024-001",
  "vigencia_seguro": "2025-12-31"
}
```

#### Paginated List Response
```json
{
  "items": [
    { vehicle object },
    { vehicle object }
  ],
  "total": 45,
  "limit": 10,
  "offset": 0
}
```

#### Health Check Response
```json
{
  "status": "healthy",
  "database_connection": true,
  "timestamp": "2025-01-28T10:30:00Z",
  "version": "1.0.0"
}
```

#### Error Response
```json
{
  "detail": "Validation failed",
  "error_code": "VALIDATION_ERROR",
  "timestamp": "2025-01-28T10:30:00Z",
  "errors": {
    "placa": "Invalid Mexican license plate format"
  }
}
```

### 4.2 Endpoint Contract Summary
- GET /api/v1/vehicles - List (200, 400, 500)
- GET /api/v1/vehicles/{id} - Retrieve (200, 400, 404, 500)
- POST /api/v1/vehicles - Create (201, 400, 500)
- PUT /api/v1/vehicles/{id} - Update (200, 400, 404, 500)
- DELETE /api/v1/vehicles/{id} - Delete (204, 400, 404, 500)
- GET /health - Health Check (200, 503)

## 5. Dependencies

### 5.1 Core Dependencies
```
fastapi==0.104.1
uvicorn==0.24.0
pymongo==4.6.0
pydantic==2.5.0
pydantic-settings==2.1.0
python-dotenv==1.0.0
```

### 5.2 Testing Dependencies
```
pytest==7.4.3
pytest-cov==4.1.0
pytest-asyncio==0.21.1
httpx==0.25.2
```

### 5.3 Development Dependencies
```
flake8==6.1.0
black==23.12.0
```

## 6. Database Configuration

### 6.1 MongoDB Connection
- Connection string via MONGODB_URL environment variable
- Default: mongodb://localhost:27017/vehicles_fleet
- Connection pool size: 50
- Connection timeout: 5000ms
- Retry logic for transient failures

### 6.2 Indexes
```
Collection: vehicles
- Index 1: placa (unique)
- Index 2: numero_economico (unique)
- Index 3: estado_vehiculo (for filtering queries)
- Index 4: fecha_alta (for sorting recent vehicles)
```

## 7. Docker Configuration

### 7.1 Services
- api: FastAPI application on port 8000
- mongodb: MongoDB instance on port 27017

### 7.2 Volumes
- mongodb_data: Persistent MongoDB storage (survives container restart)
- Bind mount: ./src for live code reloading

### 7.3 Network
- Internal bridge network for service-to-service communication
- FastAPI accesses MongoDB via hostname 'mongodb'

## 8. Environment Variables
```
MONGODB_URL=mongodb://mongodb:27017/vehicles_fleet
API_VERSION=1.0.0
LOG_LEVEL=INFO
ENVIRONMENT=development
```

## 9. Constitution Compliance Checklist

- Code Style: PEP 8 enforced with flake8
- Type Hints: All functions have type hints
- Docstrings: Google-style on all modules, classes, functions
- Error Handling: Consistent JSON error format defined
- Testing: TDD cycle RED-GREEN-VERIFY for each task
- Test Coverage: ≥90% via pytest-cov
- Commits: Task-based with [IMPL], [TEST] prefixes
- Architecture: Layered design with separation of concerns
- API Design: RESTful with /api/v1/ versioning
- Documentation: Auto-generated Swagger via FastAPI

## 10. Implementation Flow Summary
1. Setup Docker environment (MongoDB + FastAPI)
2. Create database models and validation
3. Implement repository layer (CRUD operations)
4. Implement service layer (business logic)
5. Implement route handlers (HTTP endpoints)
6. Implement health check endpoint
7. Write comprehensive tests (unit + integration)
8. Achieve ≥90% code coverage
9. Document all specs and prompts
