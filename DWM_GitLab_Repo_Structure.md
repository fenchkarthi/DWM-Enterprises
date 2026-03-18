# ╔══════════════════════════════════════════════════════════════════════╗
# ║   DWM PLATFORM — GITLAB REPO STRUCTURE                               ║
# ║   Optimized for Antigravity · CI/CD · Flexible Deployment            ║
# ╚══════════════════════════════════════════════════════════════════════╝

---

## ══════════════════════════════════════
## REPO DECISION: MONOREPO (Single Repo)
## ══════════════════════════════════════

Use ONE GitLab repository called `dwm-platform`.

**Why monorepo over polyrepo for this project:**
- Frontend + backend share type definitions and contracts
- Antigravity can read the full context across all services in one prompt
- One CI/CD pipeline sees all changes together
- One PR reviews frontend + backend changes atomically
- Simpler for a small team (1–5 people)
- Can always split later when teams grow

---

## ══════════════════════════════════════
## COMPLETE REPO STRUCTURE
## ══════════════════════════════════════

```
dwm-platform/                          ← Root (GitLab repo name)
│
├── .gitlab-ci.yml                     ← Master CI/CD pipeline
├── .gitlab/
│   ├── CODEOWNERS                     ← Who reviews what
│   ├── merge_request_templates/
│   │   ├── feature.md
│   │   ├── bugfix.md
│   │   └── hotfix.md
│   └── issue_templates/
│       ├── bug_report.md
│       └── feature_request.md
│
├── .antigravity/                      ← Antigravity config & prompts
│   ├── config.yml                     ← Antigravity project config
│   ├── context/                       ← Context files AI reads
│   │   ├── PROJECT_OVERVIEW.md        ← What this project is
│   │   ├── ARCHITECTURE.md            ← 4-service architecture explained
│   │   ├── DATA_CONTRACTS.md          ← API request/response shapes
│   │   ├── CODING_STANDARDS.md        ← How code must be written
│   │   └── DOMAIN_GLOSSARY.md         ← Business terms defined
│   └── prompts/                       ← Reusable prompt templates
│       ├── feature/
│       │   ├── new_api_endpoint.md
│       │   ├── new_ui_screen.md
│       │   ├── new_db_migration.md
│       │   └── new_service_module.md
│       ├── fix/
│       │   ├── debug_api_error.md
│       │   └── fix_ui_issue.md
│       └── review/
│           ├── code_review.md
│           └── security_review.md
│
├── docs/                              ← Living documentation
│   ├── architecture/
│   │   ├── overview.md
│   │   ├── service-map.md
│   │   └── database-schema.md
│   ├── api/                           ← Auto-generated from OpenAPI
│   ├── deployment/
│   │   ├── local-setup.md
│   │   ├── staging.md
│   │   └── production.md
│   └── specs/                        ← Original 9 DWM spec documents
│       ├── Architecture_Overview.md
│       ├── Functional_Specification.md
│       ├── System_Design.md
│       ├── Technical_Specification.md
│       ├── Data_Schema.md
│       ├── Data_Contracts.md
│       ├── Event_Model.md
│       ├── Pseudocode.md
│       └── UX_Specification.md
│
├── frontend/                          ← React + TypeScript app
│   ├── .antigravity/
│   │   └── prompts/                   ← Frontend-specific prompts
│   │       ├── new_screen.md
│   │       ├── new_component.md
│   │       └── fix_ui.md
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   ├── .env.example
│   ├── public/
│   └── src/
│       ├── app/
│       ├── features/
│       ├── components/
│       ├── hooks/
│       ├── services/
│       │   └── api/                   ← API client layer (swap point for FastAPI)
│       ├── stores/
│       └── types/
│           └── api.types.ts           ← Shared types matching backend schemas
│
├── backend/                           ← All Python FastAPI services
│   ├── .antigravity/
│   │   └── prompts/
│   │       ├── new_endpoint.md
│   │       ├── new_module.md
│   │       └── fix_bug.md
│   ├── shared/                        ← dwm_shared pip package
│   │   ├── pyproject.toml
│   │   └── dwm_shared/
│   │       ├── db/
│   │       ├── models/
│   │       ├── schemas/
│   │       ├── auth/
│   │       ├── events/
│   │       └── utils/
│   ├── services/
│   │   ├── core/                      ← port 8001
│   │   ├── standards/                 ← port 8002
│   │   ├── operations/                ← port 8003
│   │   └── governance/                ← port 8004
│   ├── gateway/                       ← port 8000
│   ├── migrations/                    ← Alembic (shared migrations)
│   │   ├── alembic.ini
│   │   ├── env.py
│   │   └── versions/
│   └── tests/
│       ├── conftest.py
│       ├── unit/
│       └── integration/
│
├── infrastructure/                    ← All deployment config
│   ├── docker/
│   │   ├── docker-compose.yml         ← Local full stack
│   │   ├── docker-compose.test.yml    ← Test environment
│   │   └── docker-compose.prod.yml    ← Production (no dev tools)
│   ├── kubernetes/                    ← K8s manifests (future)
│   │   ├── base/
│   │   └── overlays/
│   │       ├── staging/
│   │       └── production/
│   ├── nginx/
│   │   ├── nginx.conf                 ← Reverse proxy config
│   │   └── ssl/
│   └── scripts/
│       ├── setup_local.sh             ← One command local setup
│       ├── run_migrations.sh
│       ├── seed_data.sh
│       └── health_check.sh
│
├── .env.example                       ← Root env template
├── Makefile                           ← Single entry point for all commands
└── README.md                          ← Project setup guide
```

---

## ══════════════════════════════════════
## ANTIGRAVITY CONFIGURATION
## ══════════════════════════════════════

### .antigravity/config.yml
```yaml
# Antigravity project configuration
project:
  name: "SOP Flow Keeper - DWM Platform"
  description: >
    Daily Work Management platform built with React + TypeScript frontend
    and Python FastAPI backend (4-service microservices architecture).
    PostgreSQL database. Lean/TQM principles.

# Context files loaded automatically with every prompt
context:
  always_include:
    - .antigravity/context/PROJECT_OVERVIEW.md
    - .antigravity/context/ARCHITECTURE.md
    - .antigravity/context/CODING_STANDARDS.md

  include_by_path:
    # When working in frontend/ — include frontend context
    "frontend/**":
      - .antigravity/context/DATA_CONTRACTS.md
      - frontend/src/types/api.types.ts

    # When working in backend/ — include backend context
    "backend/**":
      - .antigravity/context/DATA_CONTRACTS.md
      - backend/shared/dwm_shared/schemas/enums.py

    # When working on a specific service
    "backend/services/core/**":
      - backend/services/core/modules/*/schemas.py

# Code generation rules
generation:
  # Antigravity must always follow these rules
  rules:
    - "Never generate TODO comments or stub functions"
    - "Always include tenant_id in all database queries"
    - "Always emit audit events on state-changing operations"
    - "Always use ApiResponse wrapper for all endpoint responses"
    - "Always validate version_no for optimistic concurrency on updates"
    - "Never write raw SQL — use SQLAlchemy ORM only"
    - "Always add Zod validation on frontend form schemas"
    - "Always use PermissionGate on write actions in UI"

# File patterns to always read before generating
pre_generation_reads:
  - pattern: "backend/shared/dwm_shared/schemas/enums.py"
    reason: "Ensure correct enum values are used"
  - pattern: "backend/shared/dwm_shared/schemas/common.py"
    reason: "Use correct ApiResponse structure"
  - pattern: "backend/shared/dwm_shared/models/*.py"
    reason: "Understand existing DB schema before adding tables"
```

---

### .antigravity/context/PROJECT_OVERVIEW.md
```markdown
# SOP Flow Keeper — Project Overview

## What This Project Is
A Daily Work Management (DWM) platform for manufacturing and operations
organizations. Grounded in Lean and Japanese TQM principles.

## Core Business Concepts (Understand These First)
- **Position-Based Ownership**: Every governed object (SOP, Process, Measure)
  is owned by a POSITION, not a person. When a person leaves, ownership
  auto-transfers to whoever fills the position next.
- **Standard Lifecycle**: DRAFT → SUBMITTED → APPROVED → EFFECTIVE → SUPERSEDED
- **Ownership Resolution**: Position → Active Assignment → Person (with context filtering)
- **Governance Gate**: Nothing goes EFFECTIVE without completed ApprovalRequest
- **Multi-Tenant**: All data is scoped by tenant_id. Never show cross-tenant data.

## The 4 Services
- **Core** (8001): Identity, Org, Positions, Role Sheets, People, Assignments, Config
- **Standards** (8002): Processes, PFC Designer, SOP Library, Measures
- **Operations** (8003): KPI Entry, Daily Cadence, Abnormalities, PDCA
- **Governance** (8004): Approvals, Revisions, Impact Analysis, Audit, Notifications

## Technology
- Frontend: React 18 + TypeScript + Tailwind CSS + shadcn/ui
- Backend: Python 3.12 + FastAPI + SQLAlchemy async + asyncpg
- Database: PostgreSQL (Azure PostgreSQL in production)
- Cache: Redis
- Auth: JWT (HS256, 1hr access + 7day refresh)
```

---

### .antigravity/context/CODING_STANDARDS.md
```markdown
# Coding Standards — DWM Platform

## Python / FastAPI Rules

### Every endpoint MUST:
1. Return `ApiResponse[SchemaType]` — never return raw dicts
2. Use `Depends(require_permission("resource:action"))` for auth
3. Accept `db: AsyncSession = Depends(get_db)` and commit at router level
4. Call `await emit_audit(...)` as BackgroundTask after mutations
5. Call `await publish_event(...)` within DB transaction for domain events
6. Use `version_no` check for all UPDATE operations

### Every repository MUST:
1. Filter ALL queries by `tenant_id`
2. Use SQLAlchemy `select()` statements — no raw SQL
3. Use `active_flag == True` in all reads
4. Check `version_no` in `update()` method

### Naming:
- Endpoints: snake_case function names, kebab-case URL paths
- Schemas: PascalCase (Request/Response suffix)
- Models: PascalCase (SQLAlchemy class names)
- Services: snake_case functions

## TypeScript / React Rules

### Every page MUST:
1. Show `<Skeleton>` loading state while data fetches
2. Show empty state illustration when list is empty
3. Handle error state with retry button
4. Use `PermissionGate` on all write buttons/forms

### Every form MUST:
1. Use React Hook Form + Zod schema
2. Show inline field errors
3. Disable submit button while submitting
4. Show success toast on completion
5. Show unsaved changes warning on navigate away

### API calls MUST:
1. Go through `src/services/api/{domain}.service.ts`
2. Use TanStack Query for caching and revalidation
3. Never use raw `fetch()` in components

## Database Rules
1. Every table has: tenant_id, created_at, updated_at, active_flag, version_no
2. Every query filters by tenant_id
3. Never hard delete — always soft delete (active_flag = false)
4. Optimistic concurrency: always pass version_no in updates
```

---

### .antigravity/context/ARCHITECTURE.md
```markdown
# Architecture Reference

## Service Boundaries
Each service owns its domain. Services communicate via REST HTTP calls
using typed ServiceClient classes (never direct DB access across services).

## Inter-Service Communication Pattern
```
standards-service needs to verify a position exists:
  → calls core-service GET /api/v1/positions/{id}
  → uses CoreServiceClient (circuit breaker built in)
  → if core is down: graceful degradation, not 500 error
```

## Event Pattern (Outbox)
1. Service writes to domain_event_outbox table IN THE SAME TRANSACTION
2. Background worker reads outbox and routes to handlers
3. Handlers are idempotent (check processed_event table)
4. This guarantees no lost events

## Database
- Single PostgreSQL database, shared by all 4 services
- Each service reads/writes its own tables
- No cross-service JOINs in queries
- Foreign keys across service boundaries are "soft" (no DB FK constraint)

## Auth Flow
1. User logs in → Core service returns JWT
2. JWT contains: user_id, tenant_id, role, permissions, position_id
3. Every service validates JWT via shared `get_current_user()` dependency
4. API Gateway also validates before proxying

## Key Algorithms (Location Reference)
- Ownership Resolution: backend/services/core/modules/assignments/ownership_resolver.py
- Impact Analysis: backend/services/governance/modules/impact/analyzer.py
- PFC Validation: backend/services/standards/modules/pfc/validator.py
- RAG Calculator: backend/services/standards/modules/measures/rag_calculator.py
- Stage Validator: backend/services/operations/modules/abnormalities/stage_validator.py
```

---

### .antigravity/prompts/feature/new_api_endpoint.md
```markdown
# Prompt Template: New API Endpoint

## Use this template when adding a new endpoint to any service.

---

Add a new API endpoint to the [SERVICE_NAME] service.

**Endpoint**: [HTTP_METHOD] /api/v1/[PATH]
**Service**: backend/services/[service]/
**Module**: backend/services/[service]/modules/[module]/

**What it does**: [DESCRIBE WHAT THE ENDPOINT DOES]

**Request body / query params**:
[DESCRIBE INPUT]

**Business rules to enforce**:
1. [RULE 1]
2. [RULE 2]

**Response**:
[DESCRIBE WHAT IS RETURNED]

**Events to publish**: [EVENT_TYPE or "none"]
**Audit event**: [yes/no — what action to log]

---

Generate ALL of these files, completely implemented:
1. `schemas.py` — Add Pydantic v2 Request and Response schemas
2. `repository.py` — Add repository method with tenant_id filter
3. `service.py` — Add business logic with validation + event publishing
4. `router.py` — Add FastAPI route with correct response_model and auth dependency

Follow the patterns in CODING_STANDARDS.md strictly.
Use ApiResponse[ResponseSchema] as return type.
Include version_no check if this is an UPDATE operation.
```

---

### .antigravity/prompts/feature/new_ui_screen.md
```markdown
# Prompt Template: New UI Screen

## Use this when building a new page or major feature in the frontend.

---

Build a new screen in the DWM frontend.

**Screen name**: [SCREEN_NAME]
**Route**: /[path]
**File**: frontend/src/features/[feature]/[ScreenName].tsx

**User role(s) that access this screen**: [ROLES]
**Required permissions**: [permissions list]

**What it shows**: [DESCRIBE THE LAYOUT AND CONTENT]

**Data needed** (from which service):
- [ENDPOINT 1] from [SERVICE]
- [ENDPOINT 2] from [SERVICE]

**User actions**:
1. [ACTION 1] → calls [ENDPOINT]
2. [ACTION 2] → calls [ENDPOINT]

**Special components needed** (from shared):
- StatusBadge ✓/✗
- OwnershipCard ✓/✗
- ValidationPanel ✓/✗
- PermissionGate ✓/✗

---

Generate ALL of these completely:
1. Service file: `frontend/src/services/api/[domain].service.ts` — add API calls
2. Screen component: `frontend/src/features/[feature]/[ScreenName].tsx`
3. Any sub-components needed
4. Add route to `frontend/src/app/router.tsx`

Follow CODING_STANDARDS.md:
- Use TanStack Query for data fetching
- Show Skeleton loading state
- Show empty state illustration
- Handle error state with retry
- Wrap write actions in PermissionGate
- Use React Hook Form + Zod for all forms
```

---

### .antigravity/prompts/feature/new_db_migration.md
```markdown
# Prompt Template: New Database Migration

---

Create a new Alembic migration for the following schema change:

**Change description**: [WHAT CHANGES IN THE DB]

**Tables affected**:
- [TABLE 1]: [what changes — add column / new table / new index]
- [TABLE 2]: [what changes]

**New columns must include** (if adding columns):
- tenant_id (UUID, NOT NULL) — if new table
- created_at, updated_at (TIMESTAMPTZ) — if new table
- active_flag (BOOLEAN DEFAULT TRUE) — if new table
- version_no (INTEGER DEFAULT 1) — if new table

**Indexes needed**:
- [INDEX 1]: (tenant_id, [column]) for tenant-scoped queries
- [INDEX 2]: if applicable

**Constraints**:
- [CONSTRAINT 1]: e.g., UNIQUE(tenant_id, code)
- [CONSTRAINT 2]: e.g., CHECK constraint

**RLS policy needed**: yes/no

---

Generate:
1. `backend/migrations/versions/[NNN]_[description].py` — complete Alembic migration
2. Update the corresponding SQLAlchemy model in `backend/shared/dwm_shared/models/[file].py`
3. If new endpoint data is needed: update the relevant schemas.py

The migration must be reversible (implement both upgrade() and downgrade()).
```

---

### .antigravity/prompts/feature/new_service_module.md
```markdown
# Prompt Template: New Service Module

## Use when adding an entirely new domain module to a service.

---

Add a new module to the [SERVICE_NAME] service (backend/services/[service]/).

**Module name**: [MODULE_NAME]
**What it manages**: [DOMAIN DESCRIPTION]

**Domain entities** (SQLAlchemy models needed):
- [Entity 1]: columns [list]
- [Entity 2]: columns [list]

**API endpoints needed**:
- GET /api/v1/[resource]?[filters] — list with pagination
- POST /api/v1/[resource] — create
- GET /api/v1/[resource]/{id} — get by ID
- PUT /api/v1/[resource]/{id} — update (with version_no)
- DELETE /api/v1/[resource]/{id} — soft delete

**Business rules**:
1. [RULE 1]
2. [RULE 2]

**Events this module publishes**: [list or none]
**Inter-service calls needed**: [list or none]

---

Generate ALL files:
1. Model additions in `backend/shared/dwm_shared/models/`
2. Alembic migration
3. `backend/services/[service]/modules/[module]/schemas.py`
4. `backend/services/[service]/modules/[module]/repository.py`
5. `backend/services/[service]/modules/[module]/service.py`
6. `backend/services/[service]/modules/[module]/router.py`
7. Register router in `backend/services/[service]/main.py`

Strictly follow CODING_STANDARDS.md.
```

---

## ══════════════════════════════════════
## GITLAB CI/CD PIPELINE
## ══════════════════════════════════════

### .gitlab-ci.yml
```yaml
# Complete GitLab CI/CD pipeline

stages:
  - validate      # Lint + type check (fast, runs on every push)
  - test          # Unit + integration tests
  - build         # Docker image builds
  - deploy_review # Deploy to review environment (MR only)
  - deploy_staging # Deploy to staging (main branch)
  - deploy_prod   # Deploy to production (manual trigger)

variables:
  DOCKER_REGISTRY: registry.gitlab.com/$CI_PROJECT_PATH
  PYTHON_VERSION: "3.12"
  NODE_VERSION: "20"

# ── CACHE TEMPLATES ─────────────────────────────────────

.python_cache: &python_cache
  cache:
    key: python-$CI_COMMIT_REF_SLUG
    paths: [.pip-cache/]

.node_cache: &node_cache
  cache:
    key: node-$CI_COMMIT_REF_SLUG
    paths: [frontend/node_modules/]

# ── VALIDATE STAGE ───────────────────────────────────────

lint_frontend:
  stage: validate
  image: node:20-alpine
  <<: *node_cache
  script:
    - cd frontend && npm ci
    - npm run lint
    - npm run type-check
  rules:
    - changes: [frontend/**/*]

lint_backend:
  stage: validate
  image: python:3.12-slim
  <<: *python_cache
  script:
    - pip install ruff mypy --cache-dir .pip-cache
    - cd backend
    - ruff check . --select=E,F,W,I
    - mypy shared/dwm_shared/ --ignore-missing-imports
  rules:
    - changes: [backend/**/*]

# ── TEST STAGE ───────────────────────────────────────────

test_backend_unit:
  stage: test
  image: python:3.12-slim
  <<: *python_cache
  script:
    - cd backend
    - pip install -e shared/ -r services/core/requirements.txt --cache-dir ../.pip-cache
    - pytest tests/unit/ -v --asyncio-mode=auto --tb=short -q
  coverage: '/TOTAL.*\s+(\d+%)$/'
  artifacts:
    reports:
      coverage_report:
        coverage_format: cobertura
        path: backend/coverage.xml

test_backend_integration:
  stage: test
  image: python:3.12-slim
  services:
    - postgres:16-alpine
    - redis:7-alpine
  variables:
    POSTGRES_DB: dwm_test
    POSTGRES_USER: dwm_user
    POSTGRES_PASSWORD: test_pass
    DATABASE_URL: postgresql+asyncpg://dwm_user:test_pass@postgres:5432/dwm_test
    REDIS_URL: redis://redis:6379/0
    JWT_SECRET_KEY: test-secret-key-minimum-32-characters
    ENVIRONMENT: test
  script:
    - cd backend
    - pip install -e shared/ -r services/core/requirements.txt --cache-dir ../.pip-cache
    - alembic -c migrations/alembic.ini upgrade head
    - pytest tests/integration/ -v --asyncio-mode=auto --tb=short -q
  rules:
    - changes: [backend/**/*]

test_frontend:
  stage: test
  image: node:20-alpine
  <<: *node_cache
  script:
    - cd frontend && npm ci
    - npm run test -- --coverage --watchAll=false
  artifacts:
    reports:
      coverage_report:
        coverage_format: cobertura
        path: frontend/coverage/cobertura-coverage.xml
  rules:
    - changes: [frontend/**/*]

# ── BUILD STAGE ──────────────────────────────────────────

.build_service: &build_service
  stage: build
  image: docker:24
  services: [docker:dind]
  before_script:
    - docker login -u $CI_REGISTRY_USER -p $CI_REGISTRY_PASSWORD $CI_REGISTRY
  script:
    - |
      docker build \
        -t $DOCKER_REGISTRY/$SERVICE_NAME:$CI_COMMIT_SHA \
        -t $DOCKER_REGISTRY/$SERVICE_NAME:latest \
        -f backend/services/$SERVICE_DIR/Dockerfile \
        --build-arg BUILD_DATE=$(date -u +"%Y-%m-%dT%H:%M:%SZ") \
        --build-arg GIT_COMMIT=$CI_COMMIT_SHA \
        backend/
    - docker push $DOCKER_REGISTRY/$SERVICE_NAME:$CI_COMMIT_SHA
    - docker push $DOCKER_REGISTRY/$SERVICE_NAME:latest
  rules:
    - if: $CI_COMMIT_BRANCH == "main"
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"

build_frontend:
  stage: build
  image: docker:24
  services: [docker:dind]
  before_script:
    - docker login -u $CI_REGISTRY_USER -p $CI_REGISTRY_PASSWORD $CI_REGISTRY
  script:
    - |
      docker build \
        -t $DOCKER_REGISTRY/frontend:$CI_COMMIT_SHA \
        -t $DOCKER_REGISTRY/frontend:latest \
        frontend/
    - docker push $DOCKER_REGISTRY/frontend:$CI_COMMIT_SHA
    - docker push $DOCKER_REGISTRY/frontend:latest
  rules:
    - if: $CI_COMMIT_BRANCH == "main"
    - changes: [frontend/**/*]

build_gateway:
  <<: *build_service
  variables:
    SERVICE_NAME: gateway
    SERVICE_DIR: gateway

build_core:
  <<: *build_service
  variables:
    SERVICE_NAME: core-service
    SERVICE_DIR: core

build_standards:
  <<: *build_service
  variables:
    SERVICE_NAME: standards-service
    SERVICE_DIR: standards

build_operations:
  <<: *build_service
  variables:
    SERVICE_NAME: operations-service
    SERVICE_DIR: operations

build_governance:
  <<: *build_service
  variables:
    SERVICE_NAME: governance-service
    SERVICE_DIR: governance

# ── DEPLOY REVIEW (MR Environments) ──────────────────────

deploy_review:
  stage: deploy_review
  image: alpine:latest
  environment:
    name: review/$CI_COMMIT_REF_SLUG
    url: https://$CI_COMMIT_REF_SLUG.review.dwm.yourdomain.com
    on_stop: stop_review
  script:
    - echo "Deploy to review environment"
    # Use docker-compose on review server via SSH
    - apk add --no-cache openssh-client
    - eval $(ssh-agent -s)
    - echo "$REVIEW_SSH_KEY" | ssh-add -
    - ssh $REVIEW_SERVER "cd /deployments/$CI_COMMIT_REF_SLUG && docker-compose pull && docker-compose up -d"
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"

stop_review:
  stage: deploy_review
  environment:
    name: review/$CI_COMMIT_REF_SLUG
    action: stop
  script:
    - ssh $REVIEW_SERVER "cd /deployments/$CI_COMMIT_REF_SLUG && docker-compose down"
  when: manual
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"

# ── DEPLOY STAGING ───────────────────────────────────────

deploy_staging:
  stage: deploy_staging
  image: alpine:latest
  environment:
    name: staging
    url: https://staging.dwm.yourdomain.com
  script:
    - apk add --no-cache openssh-client
    - eval $(ssh-agent -s)
    - echo "$STAGING_SSH_KEY" | ssh-add -
    - |
      ssh $STAGING_SERVER << 'EOF'
        cd /app/dwm-platform
        # Pull latest images
        docker-compose -f docker-compose.prod.yml pull
        # Run migrations first
        docker-compose -f docker-compose.prod.yml run --rm core alembic upgrade head
        # Rolling deploy
        docker-compose -f docker-compose.prod.yml up -d --no-deps core
        docker-compose -f docker-compose.prod.yml up -d --no-deps standards
        docker-compose -f docker-compose.prod.yml up -d --no-deps operations
        docker-compose -f docker-compose.prod.yml up -d --no-deps governance
        docker-compose -f docker-compose.prod.yml up -d --no-deps gateway
        docker-compose -f docker-compose.prod.yml up -d --no-deps frontend
      EOF
  rules:
    - if: $CI_COMMIT_BRANCH == "main"

# ── DEPLOY PRODUCTION ────────────────────────────────────

deploy_production:
  stage: deploy_prod
  image: alpine:latest
  environment:
    name: production
    url: https://app.dwm.yourdomain.com
  script:
    - apk add --no-cache openssh-client
    - eval $(ssh-agent -s)
    - echo "$PROD_SSH_KEY" | ssh-add -
    - ssh $PROD_SERVER "cd /app/dwm-platform && ./infrastructure/scripts/deploy_prod.sh $CI_COMMIT_SHA"
  when: manual       # ← Always manual for production
  rules:
    - if: $CI_COMMIT_BRANCH == "main"
  allow_failure: false
```

---

## ══════════════════════════════════════
## BRANCHING STRATEGY
## ══════════════════════════════════════

```
main (production-ready at all times)
  │
  ├── develop (integration branch)
  │     │
  │     ├── feature/US-FE-001-login-page
  │     ├── feature/US-BE-001-auth-service
  │     ├── feature/US-FE-060-sop-editor
  │     ├── bugfix/fix-ownership-resolution-context
  │     └── chore/update-dependencies
  │
  └── hotfix/critical-security-patch (branches from main)
```

### Branch Naming Convention
```
feature/{US-ID}-{short-description}   ← For user story work
bugfix/{issue-number}-{description}   ← For bug fixes
hotfix/{description}                  ← Critical production fixes
chore/{description}                   ← Dependencies, tooling
refactor/{description}                ← Code cleanup
```

### Merge Request Rules
- All MRs require 1 approver (or 2 for main)
- CI pipeline must pass (lint + test + build)
- Branch must be up-to-date with target
- Delete source branch after merge
- Squash commits on merge to develop
- No squash on merge to main (preserve develop history)

---

## ══════════════════════════════════════
## ANTIGRAVITY PROMPTING WORKFLOW
## ══════════════════════════════════════

### How to Prompt Antigravity Effectively

**Step 1: Always start with context**
Before writing your prompt, tell Antigravity which files to read:
```
Read these files first:
- .antigravity/context/ARCHITECTURE.md
- .antigravity/context/CODING_STANDARDS.md
- backend/shared/dwm_shared/schemas/enums.py
- backend/shared/dwm_shared/schemas/common.py

Then: [your actual request]
```

**Step 2: Use the prompt templates**
In `.antigravity/prompts/feature/` — copy the template and fill in the blanks.

**Step 3: Be specific about file paths**
Bad: "Add a new endpoint for SOP"
Good: "Add GET /api/v1/standardization/sops/{id}/steps to backend/services/standards/modules/sop/router.py. Returns ApiResponse[List[SOPStepResponse]]."

**Step 4: Reference existing patterns**
"Follow the same pattern as backend/services/core/modules/organization/router.py"

---

### Example Antigravity Prompt: New Screen
```
Context files to read:
- .antigravity/context/CODING_STANDARDS.md
- .antigravity/context/ARCHITECTURE.md
- frontend/src/components/shared/StatusBadge.tsx
- frontend/src/components/shared/OwnershipCard.tsx
- frontend/src/services/api/sop.service.ts
- frontend/src/features/sop/SOPLibrary.tsx (for pattern reference)

Task:
Build the SOP Editor screen at frontend/src/features/sop/SOPEditor.tsx
Route: /sop/:sopId/edit and /sop/new

Requirements:
1. Header section: SOP Code, Title, linked Process select, linked PFC select,
   Owner Position select (with OwnershipCard preview), Language, Criticality, Effective dates
2. Structured step table (NOT rich text) with columns:
   Step #, Title, Responsible Position, Linked PFC Node, Evidence Required, Critical
3. Click row → opens StepDetailDrawer (right side, 480px)
   Drawer fields: Title, Description, Responsible Position, Linked PFC Node,
   Input Definition, Output Definition, Evidence Requirement*, Safety Note (amber bg),
   Quality Note (blue bg), Timing Rule, Conditional Expression, Critical Flag toggle
   (Critical ON makes Evidence Requirement required)
4. Drag handle on rows for reordering via @dnd-kit
5. Tabs: Steps | Attachments | Linked Measures | Approval History
6. Sticky action bar: [Save Draft] [Submit for Approval]
7. Submit validates: owner set, ≥1 step, critical steps have evidence
8. Show ValidationPanel inline if errors on submit

Permission: STANDARD_AUTHOR, PROCESS_OWNER, PLATFORM_ADMIN can edit
REVIEWER_APPROVER, OPERATOR see read-only

Use React Hook Form + Zod. TanStack Query for data. Sonner for toasts.
Follow CODING_STANDARDS.md exactly.
```

---

### Example Antigravity Prompt: New Backend Endpoint
```
Context files to read:
- .antigravity/context/CODING_STANDARDS.md
- backend/shared/dwm_shared/schemas/common.py
- backend/shared/dwm_shared/schemas/enums.py
- backend/shared/dwm_shared/models/standardization.py
- backend/services/standards/modules/sop/service.py (for pattern)
- backend/services/standards/modules/sop/repository.py (for pattern)

Task:
Add POST /api/v1/standardization/sops/{sop_id}/submit to the standards service.

Business logic:
1. Load SOP by sop_id + tenant_id. Raise NotFoundError if not found.
2. Validate status is DRAFT or REWORK. Raise ValidationError if not.
3. Validate: owner_position_id is set
4. Validate: at least 1 step exists
5. Validate: all steps with critical_flag=True have evidence_requirement set
6. Call GovernanceClient.submit_for_approval(object_type="SOP", object_id=sop_id)
7. Update sop.status to SUBMITTED
8. Emit audit: "SOP_SUBMITTED", aggregate_type="SOP"
9. Publish domain event: EventType.SOP_SUBMITTED
10. Return ApiResponse[SOPResponse] with updated SOP

Files to modify:
- backend/services/standards/modules/sop/schemas.py — add SOPSubmitResponse
- backend/services/standards/modules/sop/service.py — add submit_sop() method
- backend/services/standards/modules/sop/router.py — add POST /{sop_id}/submit endpoint

Auth: require_permission("sop:submit")
Do not forget: commit happens in router, not service.
```

---

## ══════════════════════════════════════
## GITLAB PROJECT VARIABLES (Secrets)
## ══════════════════════════════════════

Set these in GitLab → Settings → CI/CD → Variables:

```
# Database
DB_PASSWORD_STAGING      ← PostgreSQL password (staging)
DB_PASSWORD_PROD         ← PostgreSQL password (production)
DATABASE_URL_STAGING     ← Full connection string (staging)
DATABASE_URL_PROD        ← Full connection string (production)

# Auth
JWT_SECRET_KEY_STAGING   ← 64+ char random string
JWT_SECRET_KEY_PROD      ← 64+ char random string (different from staging)

# SSH (for deployment)
REVIEW_SSH_KEY           ← Private SSH key for review server
STAGING_SSH_KEY          ← Private SSH key for staging server
PROD_SSH_KEY             ← Private SSH key for production server
REVIEW_SERVER            ← user@review-server-ip
STAGING_SERVER           ← user@staging-server-ip
PROD_SERVER              ← user@prod-server-ip

# AI
OPENAI_API_KEY           ← OpenAI key (staging/prod)

# Registry
CI_REGISTRY_USER         ← Auto-set by GitLab
CI_REGISTRY_PASSWORD     ← Auto-set by GitLab

# Azure (when ready)
AZURE_POSTGRESQL_HOST    ← .postgres.database.azure.com host
AZURE_REDIS_URL          ← Azure Cache for Redis connection string
```

---

## ══════════════════════════════════════
## LOCAL DEVELOPMENT SETUP
## ══════════════════════════════════════

### infrastructure/scripts/setup_local.sh
```bash
#!/bin/bash
# One command to set up local development

set -e

echo "=== DWM Platform — Local Setup ==="

# Check dependencies
command -v docker >/dev/null 2>&1 || { echo "Docker required"; exit 1; }
command -v python3.12 >/dev/null 2>&1 || { echo "Python 3.12 required"; exit 1; }
command -v node >/dev/null 2>&1 || { echo "Node.js 20+ required"; exit 1; }

# Copy env files
cp .env.example .env
echo "Created .env — edit with your values if needed"

# Install Python shared library
cd backend && pip install -e shared/ && cd ..
echo "Installed dwm_shared"

# Install backend dependencies
for svc in core standards operations governance; do
    pip install -r backend/services/$svc/requirements.txt
done
echo "Backend dependencies installed"

# Install frontend dependencies
cd frontend && npm install && cd ..
echo "Frontend dependencies installed"

# Start PostgreSQL + Redis
docker-compose -f infrastructure/docker/docker-compose.yml up postgres redis -d
echo "Waiting for PostgreSQL..."
sleep 5

# Run migrations
cd backend && alembic -c migrations/alembic.ini upgrade head && cd ..
echo "Migrations applied"

# Seed demo data
cd backend && python -m migrations.seed && cd ..
echo "Demo data seeded"

echo ""
echo "=== Setup Complete! ==="
echo ""
echo "Start backend:  make dev-backend"
echo "Start frontend: make dev-frontend"
echo "Start all:      make dev"
echo ""
echo "Default login: admin@demo.com / Admin@123"
```

### Makefile (root)
```makefile
.PHONY: setup dev dev-backend dev-frontend test build up down logs clean

# First-time setup
setup:
	./infrastructure/scripts/setup_local.sh

# Start everything
dev:
	$(MAKE) dev-backend &
	$(MAKE) dev-frontend

dev-backend:
	docker-compose -f infrastructure/docker/docker-compose.yml up postgres redis -d
	uvicorn backend.gateway.main:app --reload --port 8000 &
	uvicorn backend.services.core.main:app --reload --port 8001 &
	uvicorn backend.services.standards.main:app --reload --port 8002 &
	uvicorn backend.services.operations.main:app --reload --port 8003 &
	uvicorn backend.services.governance.main:app --reload --port 8004

dev-frontend:
	cd frontend && npm run dev

# Migrations
migrate:
	cd backend && alembic -c migrations/alembic.ini upgrade head

migrate-create:
	cd backend && alembic -c migrations/alembic.ini revision --autogenerate -m "$(MSG)"

seed:
	cd backend && python -m migrations.seed

# Testing
test:
	$(MAKE) test-backend
	$(MAKE) test-frontend

test-backend:
	cd backend && pytest tests/ -v --asyncio-mode=auto --tb=short

test-unit:
	cd backend && pytest tests/unit/ -v --asyncio-mode=auto

test-integration:
	docker-compose -f infrastructure/docker/docker-compose.yml up postgres redis -d
	cd backend && pytest tests/integration/ -v --asyncio-mode=auto

test-frontend:
	cd frontend && npm test -- --watchAll=false

# Docker
build:
	docker-compose -f infrastructure/docker/docker-compose.yml build

up:
	docker-compose -f infrastructure/docker/docker-compose.yml up -d

down:
	docker-compose -f infrastructure/docker/docker-compose.yml down

logs:
	docker-compose -f infrastructure/docker/docker-compose.yml logs -f --tail=50

# Utilities
lint:
	cd backend && ruff check . && cd ../frontend && npm run lint

type-check:
	cd backend && mypy shared/dwm_shared/ && cd ../frontend && npm run type-check

health:
	@for port in 8000 8001 8002 8003 8004; do \
		echo "Port $$port:" && curl -s http://localhost:$$port/health | python -m json.tool; \
	done

clean:
	docker-compose -f infrastructure/docker/docker-compose.yml down -v
	find . -type d -name __pycache__ | xargs rm -rf
	find . -name "*.pyc" -delete
	cd frontend && rm -rf node_modules dist
```

---

## ══════════════════════════════════════
## DEPLOYMENT ENVIRONMENTS
## ══════════════════════════════════════

### Three Environments

| Environment | Trigger | Purpose | URL Pattern |
|---|---|---|---|
| **Review** | Auto on every MR | Test MR changes in isolation | `{branch}.review.yourdomain.com` |
| **Staging** | Auto on merge to main | Pre-prod validation | `staging.yourdomain.com` |
| **Production** | Manual button in GitLab | Live system | `app.yourdomain.com` |

### infrastructure/docker/docker-compose.prod.yml
```yaml
# Production docker-compose — no hot reload, no dev tools
version: '3.9'

services:
  nginx:
    image: nginx:alpine
    ports: ["80:80", "443:443"]
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
    depends_on: [gateway, frontend]

  frontend:
    image: ${DOCKER_REGISTRY}/frontend:${IMAGE_TAG}
    environment:
      - VITE_API_BASE_URL=https://api.yourdomain.com
    restart: always

  gateway:
    image: ${DOCKER_REGISTRY}/gateway:${IMAGE_TAG}
    environment:
      - CORE_SERVICE_URL=http://core:8001
      - STANDARDS_SERVICE_URL=http://standards:8002
      - OPERATIONS_SERVICE_URL=http://operations:8003
      - GOVERNANCE_SERVICE_URL=http://governance:8004
    env_file: .env.prod
    restart: always

  core:
    image: ${DOCKER_REGISTRY}/core-service:${IMAGE_TAG}
    env_file: .env.prod
    restart: always
    deploy:
      replicas: 2     ← Scale core independently

  standards:
    image: ${DOCKER_REGISTRY}/standards-service:${IMAGE_TAG}
    env_file: .env.prod
    restart: always
    deploy:
      replicas: 2

  operations:
    image: ${DOCKER_REGISTRY}/operations-service:${IMAGE_TAG}
    env_file: .env.prod
    restart: always
    deploy:
      replicas: 3     ← Operations gets more replicas (daily use)

  governance:
    image: ${DOCKER_REGISTRY}/governance-service:${IMAGE_TAG}
    env_file: .env.prod
    restart: always
    deploy:
      replicas: 1
```

---

## ══════════════════════════════════════
## SPRINT-BASED DEVELOPMENT PLAN
## ══════════════════════════════════════

Each sprint creates a GitLab Milestone. User stories become GitLab Issues.

### Sprint → Branch → MR Flow

```
Sprint 1 (Foundation)
  Milestone: "Sprint 1 — Foundation"
  Issues:
    US-DB-001: database schema setup  → feature/US-DB-001-initial-schema
    US-BE-001: auth service           → feature/US-BE-001-auth-endpoints
    US-FE-001: login page             → feature/US-FE-001-login-page
    US-MS-007: sqlalchemy setup       → feature/US-MS-007-db-connection

  All 4 feature branches → MR → develop → merge to main at sprint end
```

### GitLab Issue Template: .gitlab/issue_templates/feature_request.md
```markdown
## User Story
**ID**: US-[TYPE]-[NUMBER]
**Epic**: EPIC-[NUMBER] — [Epic Name]

As a [role], I want to [action], so that [benefit].

## Acceptance Criteria
- [ ] AC1:
- [ ] AC2:
- [ ] AC3:

## Layer Breakdown
**Frontend**: [yes/no — what screen/component]
**Backend**: [yes/no — which service, which endpoint]
**Database**: [yes/no — which tables/migrations]

## Files Expected to Change
- `frontend/src/features/...`
- `backend/services/.../`
- `backend/migrations/versions/...`

## Antigravity Prompt Template
Use: `.antigravity/prompts/feature/[template].md`

## Definition of Done
- [ ] Feature implemented
- [ ] Unit tests passing
- [ ] API contract correct (matches Data Contracts spec)
- [ ] Audit event emitted
- [ ] Role-based access enforced
- [ ] Error/loading/empty states handled
- [ ] MR reviewed and approved
```

---

## ══════════════════════════════════════
## GITLAB CODEOWNERS
## ══════════════════════════════════════

### .gitlab/CODEOWNERS
```
# Global — all changes need at least 1 review
* @team-lead

# Frontend
frontend/ @frontend-dev

# Backend services
backend/services/core/ @backend-dev
backend/services/standards/ @backend-dev
backend/services/operations/ @backend-dev
backend/services/governance/ @backend-dev

# Shared library — stricter review (impacts all services)
backend/shared/ @team-lead @backend-dev

# Database migrations — very strict review
backend/migrations/ @team-lead @backend-dev

# Infrastructure
infrastructure/ @devops
.gitlab-ci.yml @devops @team-lead

# Spec documents — read-only reference
docs/specs/ @team-lead
```

---

## ══════════════════════════════════════
## QUICK REFERENCE: WHAT GOES WHERE
## ══════════════════════════════════════

| What you're doing | Where it lives | Antigravity prompt to use |
|---|---|---|
| Login, Auth, JWT | `backend/services/core/modules/auth/` | `new_api_endpoint.md` |
| Org hierarchy | `backend/services/core/modules/organization/` | `new_api_endpoint.md` |
| Positions & Role Sheets | `backend/services/core/modules/positions/` | `new_service_module.md` |
| People & Assignments | `backend/services/core/modules/assignments/` | `new_api_endpoint.md` |
| Process Registry | `backend/services/standards/modules/processes/` | `new_api_endpoint.md` |
| PFC Designer | `backend/services/standards/modules/pfc/` | `new_api_endpoint.md` |
| SOP Authoring | `backend/services/standards/modules/sop/` | `new_api_endpoint.md` |
| KPI Measures | `backend/services/standards/modules/measures/` | `new_api_endpoint.md` |
| Daily KPI Entry | `backend/services/operations/modules/kpi_entry/` | `new_api_endpoint.md` |
| Daily Cadence | `backend/services/operations/modules/cadence/` | `new_service_module.md` |
| Abnormalities | `backend/services/operations/modules/abnormalities/` | `new_api_endpoint.md` |
| Approvals | `backend/services/governance/modules/approvals/` | `new_api_endpoint.md` |
| Impact Analysis | `backend/services/governance/modules/impact/` | `new_api_endpoint.md` |
| Audit Log | `backend/services/governance/modules/audit/` | `new_api_endpoint.md` |
| New React screen | `frontend/src/features/{domain}/` | `new_ui_screen.md` |
| New shared component | `frontend/src/components/shared/` | `new_component.md` |
| New DB table | `backend/shared/dwm_shared/models/` + migration | `new_db_migration.md` |
| New shared enum | `backend/shared/dwm_shared/schemas/enums.py` | (edit directly) |
