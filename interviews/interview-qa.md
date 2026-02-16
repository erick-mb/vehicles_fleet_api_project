# QA/Testing Engineer Interview Transcript

**Date:** February 11, 2026  
**Focus:** Testing standards for Fleet Management API + Frontend  
**Context:** Data engineer with pytest experience, new to comprehensive testing but passionate about quality

---

## Phase 1: Context Setting

**Q: ¿Cuánta experiencia tienes escribiendo tests? ¿Qué frameworks has usado? ¿Cuál es tu proyecto de testing del que más orgulloso estés?**

A: Desarrollar tests es relativamente nuevo para mí, al no ser tan común en pipelines de datos. Los tests que he llegado a usar son mediante pytest. Me siento orgulloso de unos tests que hice justamente para el pipeline que te pasé. En ellos creé un archivo para cada clase (step) del ETL, y tenía un test por cada feature importante, utilizando data mockeada cuando era necesario.

**Key Insights:**
- **Framework:** pytest (excellent choice)
- **Experience:** New to testing but hands-on with pytest
- **Testing approach:** One test file per class
- **Strategy:** One test per important feature
- **Data:** Uses mock data for standardization
- **Proud of:** ETL test architecture (mirroring class structure)

---

## Phase 2: Test Structure & Naming

**Q: ¿Qué estructura prefieres para tus tests? (AAA vs Given-When-Then?) ¿Cómo escribes el nombre de un test?**

A: [After explaining AAA vs Given-When-Then difference] Prefiero Given-When-Then.

**Key Insights:**
- **Structure:** Given-When-Then (clearer than AAA for complex scenarios)
- **Nomenclature:**
  - Given = preconditions, test data setup
  - When = action (function call, API request)
  - Then = assertions (what should be true)
- **Test naming:** Should be descriptive (describe what's being tested and the expected outcome)
- **Example:** `test_create_vehicle_with_valid_placa_should_return_201()`

---

## Phase 3: Test Coverage & Typology

**Q: ¿Qué tipología de tests haces? Para ESTE proyecto, ¿cuál es tu prioridad? ¿Cuál es tu objetivo de coverage?**

A: Usualmente solo hago tests unitarios pero me gustaría implementar las 3 en este proyecto. Mi objetivo es 80% de coverage. No soy flexible en el sentido que todos los tests deberían ser atómicos—la ejecución de un test no debería afectar otro.

**Key Insights:**
- **Current:** Unit tests primarily
- **Desired:** Unit + Integration + E2E for this project
- **Coverage target:** 80% (non-negotiable)
- **Atomic tests:** CRITICAL—each test must be independent
  - No shared state between tests
  - No test dependencies (test Y shouldn't depend on test X)
  - Each test can run in any order
- **Priority for Fleet API project:**
  1. Unit tests (fastest feedback, test business logic)
  2. Integration tests (test API + database)
  3. E2E tests (test user workflows)

---

## Phase 4: Mocking vs Real Data

**Q: ¿Qué mockeas y qué no? ¿Prefieres datos reales o fixtures? ¿Cómo decides entre unit vs integration?**

A: Para los tests sí ocupo data mockeada para estandarizar el test. No tengo tan claro cómo decidir entre un test unitario y una integración.

**Clarification Provided:**

**Decision Tree: Unit vs Integration**
- **Unit Test:**
  - Test ONE function/method in isolation
  - Mock all external dependencies (database, API calls, file I/O)
  - Very fast (<1ms typical)
  - Example: Test `validate_placa()` function with mock data
  
- **Integration Test:**
  - Test MULTIPLE components together (service + repository, or endpoint + database)
  - Use REAL database (test database or in-memory)
  - Slower (10-100ms typical)
  - Tests the "integration" between components
  - Example: Test `VehicleService.create()` → `VehicleRepository.save()` → MongoDB

**Your Approach (Validated):**
- Start with integration tests (verify DB connectivity works)
- Then unit tests (verify specific logic works)
- This is valid—ensures you catch database issues early

---

## Phase 5: Edge Cases & Atomicity

**Q: ¿Qué casos edge pruebas? ¿Critical incident en testing?**

A: Principalmente datos nulos, duplicados, y errores lógicos (ej: que una asignación se haga a un camión inactivo). 

**Critical Incident:**
Fallé una integración con MongoDB porque había definido un esquema con un tipo de dato `date`, y en la integración falló porque MongoDB no soporta esos tipos nativamente. Aquí todo influyó: tener nombres de variables claros, código sencillo, y documentación de las carpetas (qué hace cada archivo y cómo se comunican) fue esencial para poder trazear el error.

**Key Learnings:**
- **Documentation matters:** Knowing data flow = faster debugging
- **Clear naming:** Variable names explain intent
- **Simple code:** Complex code is hard to test
- **Edge cases critical:** NULL, duplicates, invalid states

---

## Phase 6: E2E & Test Independence

**Q: ¿E2E tests importantes? ¿Qué herramientas?**

A: Son muy importantes, pero como no conozco tanto de frontend no estoy tan seguro.

**Answer:**
- **Yes, E2E is important** for admin interface (users will use it)
- **Tool:** Playwright (simpler than Selenium for vanilla HTML/JS)
- **What to test:** Key user workflows
  - Create vehicle → see in table
  - Edit vehicle → see updates
  - Delete vehicle → gone from table
  - Assign driver → appears in assignments
- **Atomicity in E2E:** Still critical
  - Each test cleans up after itself (delete created data)
  - Tests don't depend on each other
  - Can run in any order

---

## Summary: Your Testing Philosophy

**Value Clarity:**
1. Test structure: Given-When-Then (clear setup/action/assertion)
2. Test data: Mockeada when possible (standardized, fast)
3. Coverage: 80% (ambitious but achievable)
4. Atomicity: SACRED—never violate test independence
5. Documentation: Essential for debugging (esp. with new frameworks like Playwright)
6. Edge cases: Null, duplicate, logic errors (prevent production bugs)

**Testing Pyramid for This Project:**
```
    E2E (Playwright)    ← Few, but comprehensive (key user flows)
  Integration (API+DB)  ← Medium, tests API endpoints with real DB
  Unit (pytest)         ← Many, fast, isolated logic tests
```

**What You NEVER Do in Tests:**
- Share state between tests
- Depend on test execution order
- Mock the database in integration tests
- Skip edge case testing
- Write tests without clear assertion
