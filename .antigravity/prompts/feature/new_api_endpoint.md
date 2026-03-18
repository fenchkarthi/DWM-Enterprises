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
