---
name: qa-testing-standards
description: Testing standards for Fleet Management API and Frontend. Use for unit, integration, and E2E tests with pytest and Playwright.
---

# QA/Testing Standards (pytest + Playwright)

## Technology Stack

### Backend Testing
- **Framework:** pytest 7.4.3+
- **Coverage:** pytest-cov
- **Async support:** pytest-asyncio
- **Mock database:** mongomock or pytest test containers
- **HTTP testing:** httpx

### Frontend Testing
- **Framework:** Playwright 1.40+
- **Language:** JavaScript/TypeScript
- **Headless mode:** Yes (default)

---

## Testing Philosophy

### Principles (from backend values)
1. **Clear code is testable code** (not the other way around)
2. **Test behavior, not implementation** (focus on inputs/outputs)
3. **Real data over mocks** (mocks can hide real bugs)
4. **Atomic tests** (each test independent, no state leakage)
5. **Document why, not what** (code should speak for itself, but test intent matters)

### Testing Pyramid

```
        E2E (Few)
      ↙         ↖
  Integration    (Medium)
   ↙                ↖
Unit Tests (Many)
```

**Ratio:** 70% Unit, 20% Integration, 10% E2E

---

## Test Structure: Given-When-Then

All tests follow the GWT pattern for clarity:

```python
# Pattern
def test_given_<precondition>_when_<action>_then_<expected_result>():
    # GIVEN: Set up preconditions (data, mocks, state)
    vehicle_data = {"placa": "ABC1234", "estado_vehiculo": "ACTIVE"}
    
    # WHEN: Perform the action
    result = vehicle_service.create_vehicle(vehicle_data)
    
    # THEN: Assert the expected result
    assert result._id is not None
    assert result.placa == "ABC1234"
```

### Benefits
- **Crystal clear:** Anyone reading knows what's being tested
- **Documents behavior:** Test name = documentation
- **Easy to debug:** Know exactly which phase failed

### Examples

```python
# Unit test example
def test_given_valid_placa_when_validate_placa_then_return_true():
    # GIVEN: Valid Mexican license plate
    placa = "ABC1234"
    
    # WHEN: Validate it
    is_valid = validate_placa(placa)
    
    # THEN: Should return True
    assert is_valid is True

# Integration test example
def test_given_valid_vehicle_data_when_create_vehicle_then_saved_to_db():
    # GIVEN: Fresh database and valid vehicle data
    vehicle_data = {"placa": "ABC1234", "numero_economico": "ECON-001"}
    repository = VehicleRepository(test_db)
    
    # WHEN: Create vehicle
    created = repository.create(vehicle_data)
    
    # THEN: Should be saved with ID
    assert created._id is not None
    
    # VERIFY: Can retrieve it
    retrieved = repository.get_by_placa("ABC1234")
    assert retrieved.placa == "ABC1234"
```

---

## Test Organization

### File Structure
```
backend/
├── tests/
│   ├── conftest.py                    # Shared fixtures
│   ├── test_models.py                 # Vehicle, Driver model tests
│   ├── test_validators.py             # Validation function tests
│   ├── test_vehicle_service.py        # VehicleService business logic
│   ├── test_vehicle_repository.py     # VehicleRepository DB operations
│   ├── test_vehicle_routes.py         # API endpoint integration tests
│   ├── test_driver_service.py
│   ├── test_driver_repository.py
│   ├── test_assignment_service.py
│   ├── test_assignment_repository.py
│   └── test_routes_integration.py     # Full API integration tests

e2e/
├── tests/
│   ├── dashboard.spec.js              # E2E: Dashboard page
│   ├── vehicles.spec.js               # E2E: Create/edit/delete vehicles
│   ├── drivers.spec.js                # E2E: Create/edit/delete drivers
│   └── assignments.spec.js            # E2E: Manage assignments
└── playwright.config.js
```

### Test One Thing Per File
- `test_vehicle_service.py` = only VehicleService tests
- `test_validators.py` = only validation function tests
- Don't mix concerns (service + repository in same file)

---

## Unit Tests (pytest)

### What to Test
- **Validation functions:** Happy path + all edge cases
- **Service business logic:** Rules, calculations, state changes
- **Model schemas:** Pydantic validation
- **Error handling:** Exceptions, error messages

### What to Mock
- **Database:** Use mongomock or pytest fixtures (not real MongoDB)
- **External APIs:** HTTP calls to Google Geocoding API, etc.
- **Datetime:** Mock `datetime.now()` for deterministic tests

### What NOT to Mock
- **Core business logic:** The function/service you're testing
- **Validation logic:** Test actual validation rules
- **Data structures:** Use real Pydantic models

### pytest Fixtures (DRY Tests)

```python
# conftest.py - Shared across all test files
import pytest
from unittest.mock import MagicMock, patch

@pytest.fixture
def sample_vehicle():
    """Provide valid vehicle data for tests."""
    return {
        "placa": "TEST1234",
        "numero_economico": "ECON-TEST",
        "marca": "Kenworth",
        "modelo": "T680",
        "anno": 2023,
        "tipo_vehiculo": "TRACTOR_TRUCK",
        "capacidad_carga_kg": 25000.0,
        "numero_serie": "VIN-TEST-123",
        "estado_vehiculo": "ACTIVE"
    }

@pytest.fixture
def sample_driver():
    """Provide valid driver data for tests."""
    return {
        "nombre": "Juan Pérez",
        "licencia": "ABC123456",
        "status": "ACTIVE"
    }

@pytest.fixture
def mock_mongodb():
    """Provide mock MongoDB connection."""
    return MagicMock()

@pytest.fixture
def vehicle_repository(mock_mongodb):
    """Provide VehicleRepository with mock DB."""
    return VehicleRepository(mock_mongodb)

# Usage in test
def test_given_valid_vehicle_when_create_then_saved(vehicle_repository, sample_vehicle):
    # GIVEN: Already have vehicle_repository and sample_vehicle
    
    # WHEN: Create
    result = vehicle_repository.create(sample_vehicle)
    
    # THEN: Assert
    assert result is not None
```

### Unit Test Example: Complete

```python
# test_vehicle_service.py
import pytest
from vehicle_service import VehicleService
from src.utils.errors import ValidationError

class TestVehicleServiceCreate:
    
    def test_given_valid_data_when_create_vehicle_then_returns_vehicle(self, vehicle_service, sample_vehicle):
        """Happy path: Create vehicle with valid data."""
        # GIVEN
        service = vehicle_service
        data = sample_vehicle
        
        # WHEN
        result = service.create_vehicle(data)
        
        # THEN
        assert result._id is not None
        assert result.placa == sample_vehicle["placa"]
    
    def test_given_duplicate_placa_when_create_vehicle_then_raises_error(self, vehicle_service, sample_vehicle):
        """Error case: Duplicate placa should fail."""
        # GIVEN
        service = vehicle_service
        service.create_vehicle(sample_vehicle)  # Create first one
        
        # WHEN/THEN
        with pytest.raises(ValidationError) as exc_info:
            service.create_vehicle(sample_vehicle)  # Try duplicate
        
        assert "placa already exists" in str(exc_info.value)
    
    def test_given_missing_required_field_when_create_vehicle_then_raises_error(self, vehicle_service):
        """Error case: Missing required field."""
        # GIVEN
        incomplete_data = {"placa": "ABC1234"}  # Missing other required fields
        
        # WHEN/THEN
        with pytest.raises(ValidationError):
            vehicle_service.create_vehicle(incomplete_data)
```

---

## Integration Tests (pytest with real/test DB)

### What to Test
- **API endpoints:** Full request → response cycle
- **Service + Repository:** Business logic + database together
- **Database operations:** Create, read, update, delete with real DB
- **Error handling:** Database errors, connection failures

### Setup: Test Database

```python
# conftest.py
import pytest
from mongomock import MongoClient

@pytest.fixture(scope="session")
def test_db():
    """Create test database (mongomock for speed)."""
    client = MongoClient()
    db = client["vehicles_fleet_test"]
    yield db
    client.close()

@pytest.fixture(autouse=True)
def cleanup_db(test_db):
    """Clear database between tests (atomicity)."""
    yield
    # After each test, clean up
    test_db["vehicles"].drop()
    test_db["drivers"].drop()
    test_db["assignments"].drop()
```

### Integration Test Example

```python
# test_vehicle_routes.py
import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient

class TestVehicleRoutes:
    
    @pytest.mark.asyncio
    async def test_given_valid_vehicle_when_post_then_returns_201(self, test_db):
        """Integration: POST /api/v1/vehicles with valid data."""
        # GIVEN
        client = TestClient(app)
        vehicle_data = {
            "placa": "ABC1234",
            "numero_economico": "ECON-001",
            "marca": "Kenworth",
            "modelo": "T680",
            "anno": 2023,
            "tipo_vehiculo": "TRACTOR_TRUCK",
            "capacidad_carga_kg": 25000.0,
            "numero_serie": "VIN123",
            "estado_vehiculo": "ACTIVE"
        }
        
        # WHEN
        response = client.post("/api/v1/vehicles", json=vehicle_data)
        result = response.json()
        
        # THEN
        assert response.status_code == 201
        assert result["_id"] is not None
        assert result["placa"] == "ABC1234"
        
        # VERIFY: Can retrieve from database
        vehicle = test_db.vehicles.find_one({"placa": "ABC1234"})
        assert vehicle is not None
    
    @pytest.mark.asyncio
    async def test_given_duplicate_placa_when_post_then_returns_400(self, client, test_db):
        """Integration: Duplicate placa returns 400."""
        # GIVEN
        vehicle_data = {"placa": "ABC1234", ...}
        client.post("/api/v1/vehicles", json=vehicle_data)  # Create first
        
        # WHEN
        response = client.post("/api/v1/vehicles", json=vehicle_data)  # Try duplicate
        
        # THEN
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
```

---

## Edge Cases (Critical)

**ALWAYS test these for every feature:**

| Edge Case | Example | Why It Matters |
|-----------|---------|-------------------|
| NULL/Missing | `placa: null` | Crashes if not validated |
| Duplicates | Create vehicle with same placa twice | Business rule violation |
| Empty strings | `placa: ""` | Should fail validation |
| Wrong type | `anno: "not a number"` | Type mismatches cause errors |
| Boundary values | `capacidad_carga_kg: 0` or negative | May cause divide-by-zero later |
| Invalid states | Assign driver to INACTIVE vehicle | Violates business rules |
| Order dependency | Process updates before creates | Wrong results |
| Concurrent access | Two requests create same resource | Race conditions |

**For Fleet API specifically:**
- Vehicle with unknown vehicle type
- Driver with invalid license format
- Assignment linking inactive driver to vehicle
- Dates in wrong order (start > end)
- Negative numbers for capacity, duration
- Very long strings (name > 255 chars)
- Special characters in placa/license

```python
def test_edge_cases():
    """Test all edge cases for validation."""
    
    # NULL
    with pytest.raises(ValidationError):
        validate_placa(None)
    
    # Empty string
    with pytest.raises(ValidationError):
        validate_placa("")
    
    # Wrong type
    with pytest.raises(ValidationError):
        validate_placa(123)
    
    # Invalid format
    with pytest.raises(ValidationError):
        validate_placa("INVALID")
    
    # Valid
    assert validate_placa("ABC1234") is True
```

---

## Atomicity (SACRED RULE)

**NEVER violate test independence.**

### Good (Atomic Tests)
```python
def test_create_vehicle(vehicle_repository, sample_vehicle):
    """Each test stands alone."""
    result = vehicle_repository.create(sample_vehicle)
    assert result._id is not None

def test_get_vehicle(vehicle_repository, sample_vehicle):
    """This test doesn't depend on test_create_vehicle running first."""
    # Create vehicle (not relying on other test)
    vehicle = vehicle_repository.create(sample_vehicle)
    
    # Then test get
    retrieved = vehicle_repository.get(vehicle._id)
    assert retrieved.placa == sample_vehicle["placa"]
```

### BAD (Coupled Tests - NEVER DO)
```python
# ❌ This violates atomicity
vehicle_id = None

def test_create_vehicle():
    global vehicle_id  # BAD: shared state
    result = vehicle_repository.create(sample_vehicle)
    vehicle_id = result._id

def test_get_vehicle():
    # ❌ Depends on test_create_vehicle running first!
    # ❌ If test_create_vehicle fails, this test is broken
    retrieved = vehicle_repository.get(vehicle_id)
    assert retrieved is not None
```

### Cleanup Pattern
```python
@pytest.fixture(autouse=True)
def cleanup_after_test(test_db):
    """Cleanup automatically after each test."""
    yield  # Run test
    # After test: clean up any created data
    test_db.vehicles.drop()
    test_db.drivers.drop()
```

---

## Coverage Targets (80%)

### What to Cover
| Category | Target | Priority |
|----------|--------|----------|
| **Validation logic** | 100% | MUST |
| **Service business logic** | 90% | MUST |
| **Repository CRUD** | 80% | MUST |
| **Error handling** | 80% | MUST |
| **API endpoints** | 70% | SHOULD |
| **Utility functions** | 70% | SHOULD |

### Skip Coverage For
- Abstract base classes (interfaces)
- Configuration files
- Main entry points
- Logging statements

### Run Coverage
```bash
pytest --cov=src --cov-report=html
# Opens htmlcov/index.html in browser
```

---

## E2E Tests (Playwright)

### When to Use E2E
- Critical user workflows (create vehicle, assign driver)
- Cross-system integration (frontend + backend)
- Not for every single feature (too slow)

### Playwright Structure

```javascript
// tests/vehicles.spec.js
import { test, expect } from '@playwright/test';

test.describe('Vehicles CRUD', () => {
  
  test.beforeEach(async ({ page }) => {
    // Before each test: navigate to page
    await page.goto('http://localhost:5500/vehicles.html');
  });
  
  test('create vehicle workflow', async ({ page }) => {
    // GIVEN: User on vehicles page
    
    // WHEN: Fill form and submit
    await page.fill('#placa', 'ABC1234');
    await page.fill('#numero_economico', 'ECON-001');
    await page.click('button[type="submit"]');
    
    // THEN: Success message appears
    await expect(page.locator('text=Success')).toBeVisible();
    
    // VERIFY: Vehicle in table
    await expect(page.locator('text=ABC1234')).toBeVisible();
  });
  
  test('delete vehicle workflow', async ({ page }) => {
    // GIVEN: Vehicle exists
    // [Assume vehicle already created in previous test separately]
    
    // WHEN: Click delete
    await page.click('button.btn-delete:first-child');
    
    // THEN: Confirmation dialog appears
    await expect(page.locator('text=Are you sure?')).toBeVisible();
    
    // WHEN: Confirm delete
    await page.click('button.confirm-delete');
    
    // THEN: Vehicle removed from table
    await expect(page.locator('text=ABC1234')).not.toBeVisible();
  });
});
```

### E2E Best Practices
- **One workflow per test:** Create + verify, not create + delete in same test
- **Use selectors wisely:** ID first, then data-testid, then text
- **No waits needed:** Playwright auto-waits for elements
- **Real API:** Use real backend (not mocked API)

---

## Test Naming Convention

### Format
```
test_given_<precondition>_when_<action>_then_<expected_result>
```

### Examples
```python
# Good: Descriptive, documents the test
test_given_valid_placa_when_validate_placa_then_return_true
test_given_duplicate_placa_when_create_vehicle_then_raise_validation_error
test_given_inactive_driver_when_create_assignment_then_raise_business_rule_error

# Bad: Not descriptive enough
test_create_vehicle
test_validation
test_error_case
```

### Benefits
- **Self-documenting:** Test name = specification
- **Easy to find:** `grep "given_.*_when_.*_then"` returns all tests
- **Status visible:** Failing test name tells you what failed

---

## What I NEVER Do

❌ **Test Structure:**
- NEVER write tests without given-when-then structure
- NEVER test implementation details (if you rename internal variable, test shouldn't break)
- NEVER have tests with multiple assertions on unrelated things
- NEVER skip edge case testing

❌ **Mocking:**
- NEVER mock the database in unit tests (use mongomock)
- NEVER mock the database in integration tests (use real test DB)
- NEVER mock validation logic (test the real validation)
- NEVER mock business logic you're testing

❌ **Atomicity:**
- NEVER share state between tests
- NEVER create test dependencies ("run B only after A")
- NEVER rely on test execution order
- NEVER forget cleanup (database should be blank between tests)

❌ **Organization:**
- NEVER put multiple concerns in one test file
- NEVER have tests with vague names
- NEVER skip the `conftest.py` for shared fixtures
- NEVER duplicate test data (use fixtures)

❌ **Coverage:**
- NEVER aim for 100% coverage of everything (pointless)
- NEVER skip edge cases to hit coverage target
- NEVER commit with <80% coverage on business logic
- NEVER test setters/getters (waste of time)

---

## Running Tests

### Commands
```bash
# Run all tests
pytest

# Run specific file
pytest tests/test_vehicle_service.py

# Run specific test
pytest tests/test_vehicle_service.py::test_given_valid_data_when_create_vehicle_then_returns_vehicle

# Run with coverage
pytest --cov=src --cov-report=term-missing

# Run with verbose output
pytest -v

# Run and stop on first failure
pytest -x

# Run E2E tests
playwright test

# Run E2E with UI mode (debugging)
playwright test --ui
```

### CI/CD Integration
```bash
# Pre-commit hook
pytest --cov=src --cov-fail-under=80 || exit 1

# GitHub Actions / Pipeline
pytest --cov=src --cov-report=xml
```

---

## Test Checklist (Before Committing)

- [ ] All tests run locally: `pytest`
- [ ] Coverage meets 80%: `pytest --cov=src`
- [ ] Edge cases tested: null, empty, duplicates, invalid states
- [ ] Test names follow convention: given-when-then
- [ ] Database cleanup working: tests don't affect each other
- [ ] Mocks used correctly: Unit tests mock, Integration tests use real DB
- [ ] No test interdependencies: Can run tests in any order
- [ ] E2E covers critical workflows: Create, read, update, delete
- [ ] Error messages are user-friendly: Not technical jargon
- [ ] Logging includes context: Function name, what failed

---

## Summary

**Your Testing Pyramid:**
```
Unit Tests (pytest)        → Fast, isolated, mocked dependencies
    ↓
Integration Tests         → Real database, multiple components
    ↓
E2E Tests (Playwright)    → User workflows, real system
```

**Your Philosophy:**
1. **Clear code** is testable code
2. **Atomic tests** never share state
3. **Given-When-Then** structure for clarity
4. **80% coverage** on business logic (ambitious, aggressive)
5. **Real data** over mocks (except where necessary)
6. **Edge cases** are sacred (null, duplicate, invalid state)
7. **Test names** document behavior

**Go forth and test!**
