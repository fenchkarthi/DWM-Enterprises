# RULES.md — DWM Platform Backend Agent Rules
# Hard enforcement rules for AI code generation agents (Antigravity / Claude / Codex)
# These rules OVERRIDE any default behaviour. Follow them without exception.

---

## ══════════════════════
## CRITICAL STOP RULES
## ══════════════════════
# If any of these conditions are true, STOP and ask the user before generating code.

STOP-01: If asked to modify an existing migration file
  → Migrations are immutable. Create a NEW migration instead.
  → Say: "I cannot modify existing migrations. I will create a new migration file."

STOP-02: If asked to bypass tenant_id filtering
  → Never generate a query that returns data from multiple tenants.
  → Say: "All queries must be tenant-scoped. I cannot remove tenant_id filtering."

STOP-03: If asked to add a feature that crosses service boundaries via DB join
  → Services share one database but must NOT cross-join tables they don't own.
  → Say: "Cross-service data access must go through HTTP clients, not DB joins."

STOP-04: If asked to store secrets in code
  → Never hardcode passwords, API keys, JWT secrets, or connection strings.
  → Say: "Secrets must come from environment variables, not from code."

STOP-05: If the model file for a table doesn't exist yet
  → Do not generate service/repo code for tables that have no SQLAlchemy model.
  → Create the model + migration first, then the service code.

---

## ══════════════════════
## GENERATION RULES
## ══════════════════════

RULE-G01: READ BEFORE WRITING
  Always read these files before generating any code:
  1. backend/shared/dwm_shared/schemas/enums.py — use exact enum values
  2. backend/shared/dwm_shared/schemas/common.py — use correct response wrapper
  3. The existing module file for the service being modified — match the pattern

RULE-G02: ONE MODULE AT A TIME
  When generating a new module, generate files in this order:
  1. schemas.py (defines contracts first)
  2. repository.py (database layer)
  3. service.py (business logic)
  4. router.py (HTTP layer last)
  This order prevents forward-reference errors.

RULE-G03: COMPLETE IMPLEMENTATION ONLY
  Every function must have a complete body.
  NEVER generate:
  - `pass` in a function body
  - `raise NotImplementedError`
  - `# TODO: implement this`
  - `...` as a function body
  - Empty except blocks: `except: pass`

RULE-G04: MATCH EXISTING PATTERNS
  Before generating code for a service, read one existing module from that
  service and match its exact pattern for imports, class structure,
  and method signatures.

RULE-G05: TYPE ANNOTATIONS REQUIRED
  All function parameters and return types must have type annotations.
  FORBIDDEN: `def create_sop(data, db):`
  REQUIRED:  `async def create_sop(db: AsyncSession, tenant_id: UUID, data: SOPCreateRequest) -> SOPResponse:`

RULE-G06: ASYNC EVERYWHERE IN SERVICES
  All service methods, repository methods, and router handlers must be `async def`.
  Synchronous database calls are forbidden.

RULE-G07: NO PRINT STATEMENTS
  Use `structlog.get_logger()` for all output.
  FORBIDDEN: `print("Creating SOP...")`
  REQUIRED:  `logger.info("sop_creating", code=data.code)`

RULE-G08: NO BARE EXCEPT
  Always catch specific exception types.
  FORBIDDEN: `except: pass` or `except Exception: pass`
  REQUIRED:  `except httpx.TimeoutException as e: logger.warning(...)`

---

## ══════════════════════
## ROUTER RULES
## ══════════════════════

RULE-R01: Every route decorator must include:
  - response_model=ApiResponse[SchemaType]
  - summary="Short description"
  - description="Longer description"
  - status_code (201 for POST, 204 for DELETE, 200 default)

RULE-R02: Every route must have auth dependency:
  - Depends(require_permission("resource:action")) for most routes
  - Depends(require_role(UserRole.X)) for admin-only routes

RULE-R03: Commit only in routers:
  await db.commit() appears ONLY in router functions, AFTER service calls.

RULE-R04: Audit in background:
  background_tasks.add_task(emit_audit, ...) on EVERY POST/PUT/DELETE route.

RULE-R05: Pagination on list routes:
  All GET list endpoints must accept: page: int, page_size: int, search: str.
  Must return PaginatedData wrapper with pagination metadata.

RULE-R06: Return ApiResponse.ok() always:
  FORBIDDEN: return SOPResponse.model_validate(sop)
  REQUIRED:  return ApiResponse.ok(SOPResponse.model_validate(sop), request_id=str(uuid4()))

---

## ══════════════════════
## SERVICE RULES
## ══════════════════════

RULE-S01: Return schemas, not models:
  Service methods return Pydantic schemas (SOPResponse), not SQLAlchemy models (SOP).
  FORBIDDEN: return sop  (ORM object)
  REQUIRED:  return SOPResponse.model_validate(sop)

RULE-S02: Validate before writing:
  Always validate external references (position exists, process active, etc.)
  via HTTP client calls BEFORE touching the database.

RULE-S03: Publish events before flush:
  Call await publish_event(db, ...) BEFORE await db.flush()
  Both write to the same transaction.

RULE-S04: Never commit in service:
  Services call flush(), not commit().

RULE-S05: Log with context:
  Always bind tenant_id and actor_id to the logger at the start of service methods.
  log = logger.bind(tenant_id=str(tenant_id), actor_id=str(actor_id))

RULE-S06: Raise typed exceptions:
  Use NotFoundError, VersionConflictError, ValidationError etc.
  Never raise HTTPException from service layer.
  Never raise raw Exception with a message string.

---

## ══════════════════════
## REPOSITORY RULES
## ══════════════════════

RULE-DB01: tenant_id in every WHERE clause — zero exceptions.

RULE-DB02: active_flag in reads:
  .where(Model.active_flag == True) on all read queries.
  Only omit when the caller explicitly passes include_inactive=True.

RULE-DB03: Soft delete only:
  Set active_flag=False and updated_at=now().
  Never use db.delete(obj) or hard DELETE in repository code.

RULE-DB04: flush not commit:
  Use await db.flush() to send SQL to DB without committing.
  Refresh with await db.refresh(obj) after flush to get DB-generated values.

RULE-DB05: version_no check in update:
  if obj.version_no != expected_version: raise VersionConflictError(...)
  After successful update: obj.version_no += 1

RULE-DB06: selectinload for relationships:
  Use .options(selectinload(Model.relation)) in async context.
  Never access lazy-loaded attributes outside the db session.

RULE-DB07: No business logic in repositories:
  Repositories only contain query construction.
  Validation, permission checks, event publishing = service layer only.

---

## ══════════════════════
## SCHEMA RULES
## ══════════════════════

RULE-P01: Request schemas strip whitespace:
  model_config = {"str_strip_whitespace": True}

RULE-P02: Response schemas use from_attributes:
  model_config = {"from_attributes": True}

RULE-P03: Update schemas require version_no:
  version_no: int = Field(..., ge=1)
  This is mandatory on ALL update request schemas.

RULE-P04: Field descriptions:
  All public request fields must have Field(..., description="...").

RULE-P05: No sensitive data in responses:
  password_hash, internal tokens, raw JWT — never in any response schema.

RULE-P06: ListItem is compact:
  List response schemas (SOPListItem) include only fields needed for list display.
  Full detail (SOPResponse) is for single-object GET endpoints.

---

## ══════════════════════
## DATABASE MODEL RULES
## ══════════════════════

RULE-M01: Inherit from DomainModel:
  All governed tables inherit from DomainModel.
  This gives: tenant_id, active_flag, version_no, created_at, updated_at.

RULE-M02: UUID primary keys:
  All PKs are UUID type with default=uuid4.
  Never use integer sequences as primary keys.

RULE-M03: Tenant-scoped unique constraints:
  UNIQUE constraints always include tenant_id.
  UniqueConstraint("tenant_id", "code", name="uq_{table}_tenant_code")

RULE-M04: Required indexes:
  Every model must have indexes on:
  (tenant_id, status) if status column exists
  (tenant_id, active_flag) — partial index WHERE active_flag = true
  (tenant_id, {fk_column}) for every FK that will be used in filters
  (tenant_id, created_at) for time-based queries

RULE-M05: Cross-service FKs are soft:
  No database FK constraints for columns referencing another service's tables.
  Application code validates these. Comment the column: # Soft FK → position.position_id

RULE-M06: JSONB for flexible data:
  Use JSONB for: authority matrices, RCA data, config values, event payloads.
  Add GIN index when JSON field is queried.

---

## ══════════════════════
## MIGRATION RULES
## ══════════════════════

RULE-MIG01: Never edit existing migrations.
  Once a migration is committed, it is immutable.
  Create a new migration to fix anything.

RULE-MIG02: Both upgrade and downgrade required.
  Every migration must have a working downgrade() function.

RULE-MIG03: Nullable or default for new columns.
  Adding a column to an existing table: must be nullable or have server_default.
  Otherwise migration fails on non-empty tables.

RULE-MIG04: Descriptive names.
  Migration files: {NNN}_{action}_{table}.py
  Example: 0005_add_attachment_table.py, 0006_add_sop_version_index.py

RULE-MIG05: Run alembic check.
  After adding a model, verify no drift: alembic check
  If drift detected, generate: alembic revision --autogenerate -m "description"

---

## ══════════════════════
## TESTING RULES
## ══════════════════════

RULE-T01: Unit tests have no DB dependencies.
  Mock all database calls and HTTP client calls in unit tests.
  Use unittest.mock.AsyncMock for async methods.

RULE-T02: Test critical algorithms completely.
  These files MUST have dedicated test files:
  - ownership_resolver.py → test_ownership_resolver.py
  - impact_analyzer.py → test_impact_analyzer.py
  - rag_calculator.py → test_rag_calculator.py
  - pfc_validator.py → test_pfc_validator.py
  - stage_validator.py → test_stage_validator.py

RULE-T03: Test naming convention.
  test_{subject}_{condition}_{expected}
  Example: test_resolve_owner_no_assignment_returns_gap
           test_rag_above_red_threshold_returns_red

RULE-T04: Minimum coverage.
  80% minimum on all files in services/ and shared/
  100% on critical algorithm files listed in T02.

RULE-T05: Integration tests use real DB.
  Spin up a test PostgreSQL via docker-compose.test.yml.
  Use transaction rollback per test (not drop/recreate).

---

## ══════════════════════
## SECURITY RULES
## ══════════════════════

RULE-SEC01: No hardcoded secrets.
  API keys, passwords, JWT secrets, DB URLs → environment variables only.

RULE-SEC02: No sensitive data in logs.
  Never log: passwords, tokens, personal data (name, email, phone).
  Log IDs only, not full objects.

RULE-SEC03: CORS restricted.
  Never set allow_origins=["*"] in production.
  Use FRONTEND_URL environment variable.

RULE-SEC04: All endpoints authenticated.
  Every non-health endpoint must have auth dependency.
  No anonymous access to business data.

RULE-SEC05: Input validation.
  Use Pydantic field validators for all user input.
  Sanitize string inputs (strip whitespace, max_length limits).

---

## ══════════════════════
## INTER-SERVICE RULES
## ══════════════════════

RULE-IS01: Use ServiceClient classes only.
  Never use httpx directly in service code.
  Always go through typed client classes in services/{service}/clients/

RULE-IS02: Handle None returns gracefully.
  ServiceClient methods return None on failure.
  Service code must handle None without raising 500.

RULE-IS03: Pass tenant context.
  Every inter-service call passes: tenant_id, token, correlation_id.

RULE-IS04: No circular service calls.
  core → governance: OK
  governance → core: OK
  core → core: FORBIDDEN (use repo directly)
  governance → governance: FORBIDDEN (use repo directly)

---

## ══════════════════════
## EVENTS RULES
## ══════════════════════

RULE-E01: Use EventType enum.
  Use EventType.SOP_CREATED not the string "SOPCreated".
  All event type strings are defined in dwm_shared.schemas.enums.EventType.

RULE-E02: Events before flush.
  Call publish_event() before db.flush() — both in same transaction.

RULE-E03: Event payload is serializable.
  Event payload dict must contain only JSON-serializable types.
  Convert UUID to str(), datetime to .isoformat().

RULE-E04: Idempotent consumers.
  Any code that consumes events must check processed_event table first.
  Use handle_idempotently() wrapper from dwm_shared.

---

## ══════════════════════
## FINAL CHECKLIST
## ══════════════════════

Before declaring any code generation complete, verify:

[ ] No stubs (pass, NotImplementedError, TODO)
[ ] All queries have tenant_id in WHERE clause
[ ] All responses wrapped in ApiResponse.ok()
[ ] All updates check version_no (VersionConflictError on mismatch)
[ ] commit() only in router, flush() in service/repo
[ ] emit_audit() added as BackgroundTask in all mutating routes
[ ] publish_event() called before db.flush() in service
[ ] No raw SQL strings (except migrations)
[ ] No hardcoded UUIDs, secrets, or connection strings
[ ] All functions fully async
[ ] All functions have type annotations
[ ] No print() statements — use logger
[ ] No bare except: clauses
[ ] SKILL.md patterns followed exactly
