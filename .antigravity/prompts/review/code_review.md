# Prompt Template: Code Review

## Use this to ask Antigravity to review a set of changed files.

---

Please review the following files for correctness, quality, and compliance with our standards.

**Files to review**:
- [FILE 1]
- [FILE 2]

**Context** (what these files do):
[BRIEF DESCRIPTION]

**Specific concerns**:
- [CONCERN 1 — e.g., "Is the tenant_id filter applied correctly?"]
- [CONCERN 2 — e.g., "Is the version_no check safe?"]

---

Review checklist to apply:

### Backend
- [ ] Every endpoint returns ApiResponse[T]
- [ ] tenant_id filter on every DB query
- [ ] active_flag filter in all reads
- [ ] version_no check present in all updates
- [ ] Audit event emitted on mutations
- [ ] Domain event published in same transaction
- [ ] No raw SQL — SQLAlchemy ORM only
- [ ] Proper exception types used (NotFoundError, etc.)
- [ ] Commit happens in router, not service

### Frontend
- [ ] TanStack Query used (no raw fetch)
- [ ] Skeleton loading state present
- [ ] Empty state handled
- [ ] Error state with retry handled
- [ ] PermissionGate on all write actions
- [ ] React Hook Form + Zod on forms
- [ ] Inline field errors shown
- [ ] No TODO comments

### General
- [ ] No hardcoded IDs or credentials
- [ ] No dead code
- [ ] Naming follows conventions (CODING_STANDARDS.md)

Provide a summary of issues found, organized by severity: Critical / Warning / Suggestion.
