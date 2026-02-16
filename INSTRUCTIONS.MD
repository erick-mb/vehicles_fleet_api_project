# Day 3: AI Skills Creation & Full-Stack Development

## Course Overview

**Duration:** 8-10 hours (1-2 working days)

**Prerequisites:** Day 1 (SDD) + Day 2 (Interview-Driven TDD) Completed

**Focus:** AI Skills Creation, Knowledge Extraction, Role-Based Development

**Output:** Role-specific SKILL.md files + Full-Stack App (Docker + Vanilla Admin)

> "The skill file is not documentation—it's your coding DNA.
> When done right, AI becomes an extension of YOU."

---

## 1. Task Overview

This task is about capturing YOUR expertise—your coding patterns, preferences, decisions, and anti-patterns—into AI-readable skill files. The goal is not just to build software, but to create skills that make the AI produce code as close as possible to what YOU would write.

You will build a complete full-stack application: extending the Day 1-2 backend API and adding a vanilla HTML/CSS/JS admin interface. But the real deliverable is the SKILL FILES that encode how you code.

### 1.1 Learning Objectives

- Extract tacit coding knowledge through structured AI interviews
- Create role-specific skill files (Backend, Frontend, QA) that capture your patterns
- Understand the difference between skills vs constitution vs plan vs tasks vs agents
- Build a vanilla HTML/CSS/JS admin interface without frameworks
- Evaluate how closely AI-generated code follows your skill specifications
- Share and iterate on skills with peers to incorporate community best practices

### 1.2 The Central Insight

⚠️ **Critical Understanding**

Most developers use AI code generators by describing WHAT they want.

Expert developers also tell AI HOW they code—their patterns, conventions, preferences.

This 'HOW' is captured in SKILL FILES.

Without skills, AI makes assumptions. With skills, AI replicates YOUR style.

---

## 2. Project File Taxonomy

Before creating skills, you MUST understand what goes where. The most common mistake is putting the wrong information in the wrong file.

### 2.1 File Taxonomy Table

| File | Purpose | Content Type | Update Frequency |
|------|---------|--------------|------------------|
| SKILL.md | HOW to write code | Patterns, conventions, style | Rarely (stable patterns) |
| constitution.md | Non-negotiable rules | Security, compliance, SLAs | Very rarely (foundational) |
| plan.md | WHERE we're going | Roadmap, architecture, milestones | Per planning cycle |
| tasks.md | WHAT we're doing now | Current work items, TODOs | Daily/weekly |
| agents.md | AI agent configuration | Role definitions, boundaries | As patterns emerge |

### 2.2 Common Mistakes to Avoid

| ❌ WRONG | ✅ CORRECT |
|---------|-----------|
| "TODO: Fix login bug" in SKILL.md | Tasks go in tasks.md |
| "Always use PascalCase" in plan.md | Coding conventions go in SKILL.md |
| "Never expose API keys" in tasks.md | Security rules go in constitution.md |
| Documenting file paths like "src/auth/handlers.ts" | Use module names: "authentication module" |
| 2000+ line SKILL.md files | Keep skills under 500 lines, split by role |

### 2.3 The Golden Rule

💡 **Remember This**

- **SKILL.md** = HOW you code (patterns that apply to ANY task)
- **tasks.md** = WHAT you're building right now (specific items)
- **constitution.md** = WHAT you NEVER compromise (security, compliance)
- **plan.md** = WHERE you're going (roadmap, not code patterns)

If you're tempted to write "TODO" in SKILL.md, STOP. That's a task.

---

## 3. Skill File Formats by AI Tool

Different AI code generators use different skill file formats. This section covers the three major tools.

### 3.1 Claude Code (SKILL.md)

Claude Code uses SKILL.md files with YAML frontmatter. Skills are stored in `~/.claude/skills/skill-name/` for personal use or `.claude/skills/skill-name/` for project-level.

```yaml
---
name: backend-fastapi-skill
description: Backend API development standards for FastAPI projects.
Use when creating endpoints, models, or database operations.
---

# Backend Development Standards

## Architecture
- Follow Domain-Driven Design (DDD)
- Use Repository pattern for data access

## Naming Conventions
- Functions: snake_case (get_vehicle_by_id)
- Classes: PascalCase (VehicleRepository)
- Constants: SCREAMING_SNAKE_CASE

## What NOT To Do
- NEVER use 'any' type equivalents
- NEVER hardcode credentials
```

Key frontmatter fields:
- **name** (required): Lowercase letters, numbers, hyphens only (max 64 chars)
- **description** (required): What this does AND when to use it (max 1024 chars)
- **allowed-tools** (optional): Restrict which tools AI can use

### 3.2 GitHub Copilot (.github/copilot-instructions.md)

Copilot uses repository-wide instructions at `.github/copilot-instructions.md`:

```
This is a Python FastAPI project with MongoDB.

## Guidelines
- Use pymongo (NOT motor) for database access
- All IDs must be UUID strings
- HTTP 201 for resource creation
- HTTP 404 with {"detail": "message"} for not found

## Testing
- Use pytest with pytest-cov
- Follow AAA pattern: Arrange, Act, Assert
- Minimum 90% coverage on business logic
```

For path-specific instructions, use `.github/instructions/*.instructions.md` with applyTo frontmatter:

```yaml
---
applyTo: "**/tests/*.py"
---
## Test file requirements
- Include traceability comments to functional tests
```

### 3.3 Google Gemini (GEMINI.md / Gems)

Gemini offers custom Gems through the UI for persistent AI experts. The Gemini CLI uses GEMINI.md files similar to CLAUDE.md. The format is similar to other tools—focus on clear, specific instructions.

---

## 4. Knowledge Extraction: The Skills Interview

The most critical part of this task is EXTRACTING your tacit knowledge—the patterns you follow intuitively but rarely articulate. We use a structured interview process.

### 4.1 Why Interviews Work

Expert knowledge exists in two forms:

- **Explicit knowledge:** Easy to articulate ("I use camelCase for variables")
- **Tacit knowledge:** Intuitive, hard to verbalize ("I just know when code smells wrong")

Interviews force you to articulate tacit knowledge. The AI asks probing questions that make you explain WHY you code the way you do, not just WHAT you do.

### 4.2 Interview Mechanisms by Tool

| Tool | Interview Mechanism | How to Trigger |
|------|-------------------|----------------|
| Claude | Multi-turn conversation with probing questions | "Interview me to build a skill file for [role]. Ask questions about my patterns." |
| Copilot Chat | Inline chat with follow-up questions | Use /help then ask: "Help me document my coding preferences for this project." |
| Gemini | Conversation mode with context retention | "I want to create a custom Gem. Interview me about how I code [domain]." |

### 4.3 The Six-Phase Interview Structure

Use this structure when interviewing yourself or being interviewed by AI. Total time: ~2 hours.

| # | Phase | Focus Areas | Time |
|---|-------|-----------|------|
| 1 | Context Setting | Experience level, languages, proud projects | 10-15 min |
| 2 | Coding Style | Naming, formatting, comments, organization | 20-30 min |
| 3 | Architecture | Patterns, abstractions, code smells | 25-35 min |
| 4 | Error Handling | Exceptions, logging, edge cases | 15-20 min |
| 5 | Testing Philosophy | When to test, what to mock, coverage | 20-25 min |
| 6 | Critical Incidents | Walk through a challenging problem you solved | 20-30 min |

### 4.4 Example Interview Prompts

#### 🎤 Backend Developer Interview Prompt

```
Interview me to create a backend developer skill file.
Ask me about:
- How I structure API endpoints and handle HTTP methods
- My preferences for error handling and validation
- Database access patterns I prefer
- Security practices I always follow
- What I consider code smells in backend code
Ask follow-up questions based on my answers.
Capture both what I DO and what I NEVER do.
```

#### 🎨 Frontend Developer Interview Prompt

```
Interview me to create a frontend developer skill file.
Focus on vanilla HTML/CSS/JS (no frameworks).
Ask me about:
- CSS methodology (BEM, naming conventions)
- JavaScript module patterns
- Event handling and delegation
- Accessibility requirements
- How I structure files and folders
For each answer, ask WHY I prefer that approach.
```

#### 🧪 QA/Tester Interview Prompt

```
Interview me to create a QA skill file.
Ask me about:
- Test structure (AAA, Given-When-Then, etc.)
- What makes a good test name
- When to use unit vs integration vs E2E tests
- What I mock and what I don't
- Coverage expectations and where I'm flexible
Ask for specific examples from past testing work.
```

### 4.5 Probing Techniques

When the AI interviews you (or when you interview a peer), use these techniques:

| Technique | Purpose | Example |
|-----------|---------|---------|
| Laddering Down | Get specific examples | "Can you show me a specific case where you applied that?" |
| Laddering Up | Find underlying principles | "What principle underlies that preference?" |
| Contrasting | Force choice between options | "Option A: [approach]. Option B: [approach]. Which and why?" |
| Anti-Pattern Elicitation | Capture what NOT to do | "What makes you cringe when you see it in code?" |

---

## 5. Creating Role-Based Skill Files

You will create THREE separate skill files, one for each role. This separation is critical—different roles have different concerns, patterns, and conventions.

### 5.1 Required Skill Files

| Skill File | Scope |
|-----------|-------|
| backend-skill.md | FastAPI endpoints, MongoDB operations, error handling, validation, security |
| frontend-skill.md | Vanilla HTML/CSS/JS, admin interface, forms, tables, accessibility, fetch API |
| qa-skill.md | pytest patterns, E2E testing, Page Objects, assertions, coverage |

### 5.2 Backend Skill Template

Your backend skill should cover these sections at minimum:

```yaml
---
name: backend-fastapi-mongodb
description: Backend API development for Fleet Management.
Use for endpoints, models, database operations, validation.
---

# Backend Development Standards

## Technology Stack
- Python 3.11+ with FastAPI
- MongoDB with pymongo (NOT motor)
- Docker and Docker Compose for deployment
- pytest with pytest-cov for testing

## Architecture Patterns
[Your patterns: DDD? Hexagonal? Repository?]

## API Design
[Your HTTP conventions, URL patterns, response formats]

## Error Handling
[Your exception patterns, error responses, logging]

## Validation
[Your input validation approach, Pydantic patterns]

## Database Access
[Your MongoDB patterns, query structure, indexing]

## Docker Patterns
[Your Dockerfile conventions, compose structure, env vars]

## Security
[Your authentication, authorization, data protection]

## What I NEVER Do
[Anti-patterns specific to backend]
```

### 5.3 Frontend Skill Template (Vanilla HTML/CSS/JS)

Your frontend skill focuses on vanilla web development without frameworks:

```yaml
---
name: frontend-vanilla-admin
description: Vanilla HTML/CSS/JS admin interface development.
Use for creating admin dashboards, forms, tables, modals.
---

# Frontend Development Standards (No Frameworks)

## CSS Methodology
[BEM? Utility classes? Custom properties for theming?]

## JavaScript Patterns
[ES6 modules? Event delegation? State management?]

## File Organization
[How you structure HTML, CSS, JS files]

## Fetch API Patterns
[Your approach to API calls, error handling, loading states]

## Accessibility (WCAG 2.1 AA)
[Semantic HTML, ARIA, keyboard navigation, contrast]

## Component Patterns
[How you create reusable UI patterns without frameworks]

## What I NEVER Do
[Anti-patterns specific to frontend]
```

### 5.4 QA Skill Template

Your QA skill defines testing standards:

```yaml
---
name: qa-testing-standards
description: Testing standards for Fleet Management API.
Use for unit, integration, and E2E tests.
---

# Testing Standards

## Test Structure
[AAA? Given-When-Then? Your preferred structure]

## Test Naming
[Your naming convention for test functions]

## Unit Tests
[What you test, what you mock, isolation rules]

## Integration Tests
[Database tests, API tests, boundaries]

## E2E Tests
[Playwright patterns, Page Objects, selectors]

## Coverage Requirements
[Your coverage targets and where you're flexible]

## What I NEVER Do
[Anti-patterns: flaky tests, shared state, etc.]
```

---

## 6. Task Requirements

### 6.1 Phase 1: Skills Extraction (2-3 hours)

Before writing any code, extract your skills through interviews.

| Activity | Output | Time |
|----------|--------|------|
| Backend Interview | Interview transcript + backend-skill.md draft | 45 min |
| Frontend Interview | Interview transcript + frontend-skill.md draft | 45 min |
| QA Interview | Interview transcript + qa-skill.md draft | 45 min |
| Peer Review | Feedback incorporated, skills refined | 30 min |

💡 **Interview Tips**

- Save the FULL conversation transcript—it's a deliverable
- When AI asks a question, don't just answer—explain your reasoning
- If you're not sure about a preference, say so—that's valid!
- Include concrete examples and counter-examples
- Ask the AI to summarize your patterns at the end

### 6.2 Phase 2: Backend Implementation (2-3 hours)

Using your backend-skill.md, extend the Day 1-2 API with these requirements:

🐍 **Technology Stack (Same as Days 1-2)**

- Python 3.11+ with FastAPI framework
- MongoDB for data persistence
- Docker and Docker Compose for containerization
- pytest for testing with mongomock or test containers
- All services must run via: `docker-compose up`

**Functional Requirements:**

- **Vehicles CRUD:** Already implemented in Day 1-2 (verify skill compliance)
- **Drivers CRUD:** Create, Read, Update, Delete + status transitions
- **Assignments CRUD:** Link drivers to vehicles with date ranges
- **Statistics endpoint:** GET /api/v1/stats with counts and summaries
- **All code MUST follow your backend-skill.md patterns**

**Docker Requirements:**

- Dockerfile for the FastAPI application
- docker-compose.yml with api and mongodb services
- Environment variables for configuration (DB connection, etc.)
- Health check endpoint: GET /health
- Volume for MongoDB data persistence

### 6.3 Phase 3: Frontend Implementation (2-3 hours)

Using your frontend-skill.md, build a vanilla admin interface:

📋 **Admin Interface Requirements**

- **Dashboard page:** Show stats (vehicle count, driver count, active assignments)
- **Vehicles page:** CRUD table with add/edit/delete modals
- **Drivers page:** CRUD table with status indicators
- **Assignments page:** CRUD with driver/vehicle dropdowns
- **Responsive layout:** Works on desktop and tablet
- **Accessibility:** Keyboard navigation, ARIA labels, proper contrast
- **NO FRAMEWORKS:** Pure HTML, CSS, JavaScript (ES6+ modules allowed)

**Recommended file structure:**

```
frontend/
├── index.html # Dashboard
├── vehicles.html # Vehicles CRUD
├── drivers.html # Drivers CRUD
├── assignments.html # Assignments CRUD
├── css/
│   ├── main.css # Global styles, CSS custom properties
│   ├── components.css # Reusable component styles
│   └── pages/ # Page-specific styles
└── js/
    ├── main.js # Shared utilities, API client
    ├── components/ # Reusable JS components
    └── pages/ # Page-specific scripts
```

### 6.4 Phase 4: Testing (1-2 hours)

Using your qa-skill.md, create comprehensive tests:

- **Unit tests:** Model validation, utility functions
- **Integration tests:** API endpoint testing with test database
- **E2E tests:** Playwright tests for admin interface flows
- **All tests MUST follow your qa-skill.md patterns**
- **Minimum coverage:** 80% backend, key flows for E2E

### 6.5 Phase 5: Skill Evaluation (1 hour)

Evaluate how closely the generated code followed your skills:

- Create a skill adherence checklist from each skill file
- Review code against the checklist
- Document deviations and why they occurred
- Refine skill files based on lessons learned
- Calculate a skill adherence score (see Section 8)

---

## 7. Deliverables

| # | Deliverable | Description |
|---|-------------|-------------|
| 1 | backend-skill.md | Backend development skill file (min 200 lines) |
| 2 | frontend-skill.md | Frontend development skill file (min 200 lines) |
| 3 | qa-skill.md | QA/Testing skill file (min 150 lines) |
| 4 | interview-backend.md | Full AI interview transcript for backend role |
| 5 | interview-frontend.md | Full AI interview transcript for frontend role |
| 6 | interview-qa.md | Full AI interview transcript for QA role |
| 7 | Backend API (Python) | FastAPI with Vehicles, Drivers, Assignments, Stats |
| 8 | Docker Setup | Dockerfile + docker-compose.yml + .env.example |
| 9 | Frontend Admin | Vanilla HTML/CSS/JS admin interface (4 pages) |
| 10 | Test Suite | Unit, integration, and E2E tests (pytest + Playwright) |
| 11 | skill-adherence-report.md | Self-evaluation of how closely code followed skills |

### 7.1 Required Project Structure

```
project/
├── skills/ # YOUR SKILL FILES
│   ├── backend-skill.md
│   ├── frontend-skill.md
│   └── qa-skill.md
├── interviews/ # INTERVIEW TRANSCRIPTS
│   ├── interview-backend.md
│   ├── interview-frontend.md
│   └── interview-qa.md
├── specs/ # FROM DAY 1-2
│   ├── constitution.md
│   ├── spec.md
│   ├── plan.md
│   └── tasks.md
├── backend/ # API CODE (Python)
│   ├── app/
│   │   ├── main.py
│   │   ├── models/
│   │   ├── routes/
│   │   └── database.py
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/ # ADMIN INTERFACE
│   ├── index.html
│   ├── css/
│   └── js/
├── e2e/ # E2E TESTS
│   └── tests/
├── docker-compose.yml # DOCKER ORCHESTRATION
├── .env.example # ENV TEMPLATE
└── skill-adherence-report.md # EVALUATION
```

---

## 8. Acceptance Criteria & Scoring

**Total: 100 points. Minimum to pass: 80 points.**

| Category | Points | Criteria |
|----------|--------|----------|
| **Skill File Quality** | 25 | Backend skill (10 pts): Complete sections, specific patterns, antipatterns. Frontend skill (10 pts): CSS methodology, JS patterns, accessibility rules. QA skill (5 pts): Test patterns, coverage rules, naming conventions |
| **Interview Quality** | 15 | Depth of answers: Explains WHY, not just WHAT. Specific examples: Concrete code examples, not abstract statements. Anti-patterns captured: Clear "what NOT to do" sections |
| **Skill Adherence** | 25 | Backend code follows skill: API patterns, error handling match skill file. Frontend code follows skill: CSS, JS patterns match skill file. Tests follow QA skill: Test structure, naming match skill file |
| **Implementation Quality** | 25 | Backend API works: All CRUD endpoints functional. Frontend works: All pages functional, responsive, accessible. Tests pass: 80%+ coverage backend, E2E key flows |
| **Self-Evaluation Report** | 10 | Honest assessment: Identifies deviations and explains why. Skill refinement: Suggests improvements to skill files |

### 8.1 Skill Adherence Checklist Template

Use this template to evaluate your own code against your skills:

```markdown
## Backend Skill Adherence

### Architecture Patterns
- [ ] DDD/Repository pattern used as specified
- [ ] File structure matches skill

### API Design
- [ ] URL patterns match skill (e.g., /api/v1/...)
- [ ] HTTP status codes match skill
- [ ] Response format matches skill

### Error Handling
- [ ] Exception types match skill
- [ ] Error response format matches skill

### Anti-Patterns Avoided
- [ ] No violations of "What I NEVER Do" section

### Deviation Log
| Location | Deviation | Reason |
|----------|-----------|--------|
| ... | ... | ... |
```

---

## 9. Skills Sharing & Community Best Practices

One of the most powerful aspects of skill files is that they can be SHARED. Your skills represent your expertise—sharing them helps others and invites feedback.

### 9.1 Why Share Skills?

| Benefits | Risks to Mitigate |
|----------|-------------------|
| Team consistency—everyone gets same AI guidance | Over-standardization—allow project overrides |
| Knowledge preservation—tribal knowledge encoded | Outdated practices—version control, regular reviews |
| Faster onboarding—juniors get senior guidance | Context mismatch—customize before adopting |
| Standards enforcement—patterns auto-applied | Security leakage—review before public sharing |

### 9.2 Sharing Exercise (Bonus)

🤝 **Skill Sharing Activity**

1. Exchange skill files with a peer/classmate
2. Use their skill file to generate code for a small task
3. Evaluate: Did the AI produce code that matches their style?
4. Provide feedback: What was clear? What was missing?
5. Incorporate feedback into your own skill file

This exercise reveals gaps in your skill files—things you assumed were obvious but weren't specified. It also exposes different coding philosophies that can enrich your own approach.

### 9.3 Community Skill Repositories

For reference, here are community skill repositories where experts share their skills:

- [github.com/anthropics/skills](https://github.com/anthropics/skills) - Official Anthropic skills (62k+ stars)
- [github.com/PatrickJS/awesome-cursorrules](https://github.com/PatrickJS/awesome-cursorrules) - 35k+ stars, 100+ frameworks
- [cursor.directory](https://cursor.directory) - Searchable skill directory
- [github.com/awesome-copilot](https://github.com/awesome-copilot) - Copilot agents and instructions

Use these as inspiration, but NEVER copy directly. Your skill file should reflect YOUR patterns, not someone else's.

---

## 🎯 Remember the Goal

1. Your **SKILL FILES** tell the AI HOW to write code like you
2. Your **INTERVIEWS** extract tacit knowledge you didn't know you had
3. Your **IMPLEMENTATION** proves the skills work
4. Your **EVALUATION** reveals gaps to improve

Good luck! The best skill files evolve through use. Don't aim for perfection—aim for iteration.
