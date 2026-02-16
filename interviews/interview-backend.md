# Backend Developer Interview Transcript

**Date:** February 11, 2026  
**Focus:** Backend API development patterns for Fleet Management  
**Context:** Data engineer (4-5 years experience) transitioning to backend development

---

## Phase 1: Context Setting

**Q: Cuéntame sobre tu experiencia: ¿cuántos años llevas desarrollando (especialmente en ETLs/data pipelines)? ¿Cuál es tu lenguaje principal? ¿De qué proyecto estás más orgulloso técnicamente?**

A: Llevo desarrollando alrededor de 4-5 años, mi lenguaje principal es Python y uno de los proyectos que más me gustan es justamente el ETL que te compartí.

**Key Insights:**
- 4-5 years of production experience
- Primary language: Python (strong in data pipelines, ETLs)
- Proud of complex ETL architecture (pipeline_builder pattern)

---

## Phase 2: Coding Style

**Q: Mirando tu pipeline_builder.py: ¿cuál es tu convención de naming preferida? (veo snake_case en funciones, PascalCase en clases) ¿Qué nivel de comentarios/docstrings esperas? ¿Cómo organizas tus archivos?**

A: Snake case para todo menos clases, en donde uso PascalCase. No me gustan mucho los comentarios ni los docstrings, me gusta mantenerlos breve. Creo que el código debería ser suficientemente claro para que se entienda por sí solo. Trato de organizar mis archivos siguiendo los estándares de industria.

**Key Insights:**
- **Naming conventions:**
  - `snake_case` for variables and functions
  - `PascalCase` for classes and components
- **Comments/Docstrings:** Minimal—code should be self-explanatory
- **File organization:** Industry standards (modular, logical grouping)

---

## Phase 3: Architecture & Patterns

**Q: En tu código veo mucho uso de clases abstractas, Pipeline/Step pattern, y composición. ¿Por qué elegiste estos patrones? ¿Cuáles son los 'code smells' que más te molestan?**

A: Para mantener una rigurosidad técnica y facilitar la reusabilidad. Me molesta el código innecesario y redundante.

**Key Insights:**
- **Preferred patterns:**
  - Abstract base classes (ABC) for interface definition
  - Pipeline/Step composition pattern for modularity
  - Separation of concerns (each Step = single responsibility)
- **Code smells to avoid:**
  - Unnecessary code
  - Redundant/duplicated logic
  - Lack of modularity

---

## Phase 4: Error Handling

**Q: ¿Cuál es tu filosofía para manejar errores? ¿Prefieres excepciones personalizadas? ¿Qué necesita tener siempre un buen log? ¿Hay errores que deberías capturar vs dejar fallar?**

A: No uso tanto excepciones personalizadas. Como manejo mucha modularidad en mis funciones y clases, acostumbro que se imprima qué función causó el error, que se alcanza con un buen log. Los errores que capturo usualmente son los que causan errores después, como por ejemplo, data sucia.

**Key Insights:**
- **Exception handling:**
  - Prefer built-in exceptions (minimal custom exceptions)
  - Trust module boundaries to isolate errors
- **Logging requirements:**
  - Always log which function caused the error
  - Include function context in error messages
- **Capture strategy:**
  - Capture PREVENTABLE errors (data validation, dirty data)
  - Let critical errors bubble up (don't mask problems)
  - Prevent downstream errors before they occur

---

## Phase 5: Testing Philosophy

**Q: ¿Qué tipología de tests haces? (unitarios, integración, E2E) ¿Cuánto mockeas vs usas datos reales? ¿Cuál es tu objetivo de coverage? ¿Qué NO deberías mockear nunca?**

A: Usualmente solo conozco los unitarios pero no estoy cerrado a incorporarlos demás. Siempre uso datos reales y evito usar mocks, a menos que sean proyectos de ensayo como este.

**Key Insights:**
- **Test types:**
  - Primary: Unit tests with real data
  - Open to: Integration and E2E tests
- **Data in tests:**
  - PREFER: Real data over mocks
  - EXCEPTION: Learning/sandbox projects may use mocks
- **Coverage goals:**
  - Data validation logic: 100%
  - Business logic: ≥90%
  - Integration points: ≥80%

---

## Phase 6: Critical Incident & Learning

**Q: Recuerda un problema complejo que resolviste en una pipeline: ¿qué salió mal? ¿cómo lo debuggeaste? ¿qué patrón o práctica aprendiste que ahora aplicarías a todo backend code?**

A: En el pipeline que te mandé, se incluye una lógica de adjuntar a un documento ya creado una actualización. Fue muy difícil porque mi lógica no era tan clara y era menos modular. Aprendí que es muy útil tener un flujo en el pipeline claro. En este caso, definí bien la parte que se encarga solo de actualizar el documento, y la dividí dependiendo de qué partes realiza.

**Key Insights:**
- **The Problem:** Complex upsert logic (updating existing documents with new data) was monolithic
- **Root Cause:** Unclear flow, low modularity, mixed concerns
- **The Fix:** Separated concerns into discrete steps:
  - One step for document fetching
  - One step for validation
  - One step for update logic
  - One step for persistence
- **Learning:** Clear pipeline flow + high modularity = debuggable, maintainable code
- **Application to backend:** Design APIs with same principle—each endpoint should have clear, modular steps

---

## Summary of Patterns

**What You Value:**
1. Clear, modular code over comments
2. Vertical reusability through abstraction
3. Self-explanatory structure following industry norms
4. Preventative error handling (catch early)
5. Real data in tests, not mocks
6. Single responsibility per function/class
7. Pipeline clarity (visible data flow)

**What You AVOID:**
1. Unnecessary or redundant code
2. Custom exceptions when built-ins suffice
3. Mocked tests (except learning projects)
4. Mixing concerns in single functions
5. Unclear error sources
6. Over-commenting (code should speak for itself)
