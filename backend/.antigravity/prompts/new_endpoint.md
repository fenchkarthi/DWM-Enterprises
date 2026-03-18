# Prompt Template: New Backend Endpoint

## Use when adding an endpoint to an existing service module.

---

Add a new API endpoint to the [SERVICE_NAME] service.

**Endpoint**: [HTTP_METHOD] /api/v1/[PATH]
**Module**: backend/services/[service]/modules/[module]/

**What it does**: [DESCRIBE]

**Business rules**:
1. [RULE 1]
2. [RULE 2]

**Events to publish**: [EVENT_TYPE or none]
**Audit**: [yes/no]

---

Generate ALL files, completely implemented:
1. `schemas.py` — Pydantic v2 Request / Response schemas
2. `repository.py` — DB method with tenant_id filter
3. `service.py` — Business logic, validation, events
4. `router.py` — FastAPI route with ApiResponse return type

Follow CODING_STANDARDS.md. Commit in router, not service.
