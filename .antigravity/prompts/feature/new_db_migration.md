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
