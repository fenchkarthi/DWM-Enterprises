# Prompt Template: New Backend Module

## Use when adding an entire new domain module to a service.

---

Add a new module to the [SERVICE_NAME] service.

**Module name**: [MODULE_NAME]
**Path**: backend/services/[service]/modules/[module]/
**What it manages**: [DOMAIN DESCRIPTION]

**Models needed** (in backend/shared/dwm_shared/models/):
- [Entity]: columns [list]

**Endpoints**:
- GET /api/v1/[resource] — list with pagination
- POST /api/v1/[resource] — create
- GET /api/v1/[resource]/{id} — get by ID
- PUT /api/v1/[resource]/{id} — update with version_no
- DELETE /api/v1/[resource]/{id} — soft delete

**Business rules**:
1. [RULE 1]

**Events published**: [list or none]

---

Generate ALL files:
1. Model + Alembic migration
2. schemas.py, repository.py, service.py, router.py
3. Register in backend/services/[service]/main.py

Follow CODING_STANDARDS.md strictly.
