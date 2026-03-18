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

### Error Handling:
- Use custom exception classes: `NotFoundError`, `ValidationError`, `ConflictError`
- Never let DB exceptions propagate to the client
- Always return meaningful error messages in `ApiResponse.error`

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

### Component Rules:
- Prefer composition over inheritance
- Extract reusable logic into custom hooks (`src/hooks/`)
- Shared UI components go in `src/components/shared/`
- Feature-specific components stay in `src/features/{domain}/`
- Use `cn()` utility for conditional classNames

## Database Rules
1. Every table has: `tenant_id`, `created_at`, `updated_at`, `active_flag`, `version_no`
2. Every query filters by `tenant_id`
3. Never hard delete — always soft delete (`active_flag = false`)
4. Optimistic concurrency: always pass `version_no` in updates
5. All migrations must be reversible (implement both `upgrade()` and `downgrade()`)
6. Add composite index on `(tenant_id, <primary_lookup_column>)` for all tables

## Testing Rules
- Unit tests: pure functions and services (mock DB)
- Integration tests: test against real Postgres (test DB)
- Test file naming: `test_{module_name}.py`
- Minimum 80% coverage on service layer
- Every new endpoint needs at least one happy path + one error path test
