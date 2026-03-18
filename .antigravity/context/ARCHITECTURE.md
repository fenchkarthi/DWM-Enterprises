# Architecture Reference

## Service Boundaries
Each service owns its domain. Services communicate via REST HTTP calls
using typed ServiceClient classes (never direct DB access across services).

## Service Map
| Service    | Port | Domain |
|------------|------|--------|
| Gateway    | 8000 | API proxy, auth, routing |
| Core       | 8001 | Identity, Org, Positions, Role Sheets, People, Assignments |
| Standards  | 8002 | Processes, PFC Designer, SOP Library, Measures |
| Operations | 8003 | KPI Entry, Daily Cadence, Abnormalities, PDCA |
| Governance | 8004 | Approvals, Revisions, Impact Analysis, Audit |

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
- Ownership Resolution: `backend/services/core/modules/assignments/ownership_resolver.py`
- Impact Analysis: `backend/services/governance/modules/impact/analyzer.py`
- PFC Validation: `backend/services/standards/modules/pfc/validator.py`
- RAG Calculator: `backend/services/standards/modules/measures/rag_calculator.py`
- Stage Validator: `backend/services/operations/modules/abnormalities/stage_validator.py`

## Module Structure (per service)
```
backend/services/{service}/
├── main.py              ← FastAPI app, router registration, lifespan
├── requirements.txt
├── Dockerfile
└── modules/
    └── {module}/
        ├── schemas.py   ← Pydantic v2 request/response models
        ├── models.py    ← SQLAlchemy ORM models (or in shared/)
        ├── repository.py ← DB queries (tenant_id filtered)
        ├── service.py   ← Business logic, validation, events
        └── router.py    ← FastAPI routes
```
