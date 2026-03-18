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
