# Constitution: Vehicles Fleet API

## 1. Coding Standards
- **Language**: Python 3.11+
- **Framework**: FastAPI
- **Code Style**: PEP 8 compliance (checked with flake8)
- **Type Hints**: Mandatory for all function signatures
- **Docstrings**: Minimal and concise docstrings for public functions and classes only (code should be self-explanatory)
- **Line Length**: Maximum 100 characters
- **Imports**: Organized in 3 groups (stdlib, third-party, local)

## 2. Architecture Principles
- **API Design**: RESTful endpoints only, no RPC-style calls
- **Versioning**: All endpoints prefixed with `/api/v1/`
- **Separation of Concerns**: 
  - Routes layer (FastAPI routers)
  - Service layer (business logic)
  - Repository layer (database operations)
  - Models layer (Pydantic schemas + MongoDB models)
- **Error Responses**: All errors return JSON with `{"detail": "message", "error_code": "CODE"}`
- **Status Codes**: Follow HTTP conventions (200, 201, 400, 404, 500, 503)

## 3. Testing Requirements
- **Framework**: pytest + pytest-cov
- **Minimum Coverage**: 80% code coverage (excluding __pycache__, migrations)
- **TDD Cycle**: RED → GREEN → VERIFY for every task
- **Test Organization**: 
  - Unit tests for services and models
  - Integration tests for API endpoints
  - Fixtures for reusable test data
- **Test Execution**: Single command: `pytest --cov=src --cov-report=term-missing`

## 4. Error Handling Patterns
- **Validation Errors**: 400 Bad Request with field-level details
- **Not Found**: 404 Not Found with resource identifier
- **Database Errors**: 500 Internal Server Error (no sensitive details exposed)
- **Service Unavailable**: 503 Service Unavailable when MongoDB unreachable
- **Consistent Format**:
  ```json
  {
    "detail": "Human-readable error message",
    "error_code": "ERROR_CODE",
    "timestamp": "ISO-8601 timestamp"
  }
  ```

## 5. Commit Strategy
- **Commit Format**: `[PHASE] Task-ID: Brief description`
- **Examples**:
  - `[PHASE1] Constitution complete`
  - `[PHASE2] Spec review approved`
  - `[IMPL] T001: Implement GET /vehicles endpoint`
  - `[TEST] T001: Add integration tests for vehicles list`
- **Commits are atomic**: One logical change per commit
- **Commit frequency**: After each red-green-verify cycle

## 6. Database Standards
- **Database**: MongoDB (local instance via Docker)
- **ODM**: PyMongo
- **Collections**: `vehicles` with proper indexing
- **Persistence**: Docker volume for data persistence
- **Connection**: Via environment variable `MONGODB_URL`

## 7. Infrastructure Standards
- **Containerization**: Docker + Docker Compose
- **Services**: FastAPI application + MongoDB
- **Health Check**: `/health` endpoint reporting service status
- **Environment**: `.env` file for configuration (not committed)
- **Startup Command**: `docker-compose up` from clean state

## 8. Documentation Standards
- **API Documentation**: Auto-generated via Swagger UI (/docs)
- **README.md**: Setup, installation, and usage instructions
- **prompts-log.md**: Log all AI interactions with iterations and decisions
- **Specs**: Version-controlled in `specs/` folder, never deleted (only evolved)

## 9. Success Criteria
This constitution is successful when:
1. All code follows these standards without exception
2. Every commit references a task ID
3. Test coverage never drops below 80%
4. The application runs with `docker-compose up` from clean state
5. All API responses follow the error handling format
