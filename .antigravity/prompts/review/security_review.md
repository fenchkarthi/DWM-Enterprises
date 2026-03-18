# Prompt Template: Security Review

## Use before releasing to production or after significant auth/data changes.

---

Please perform a security review of the following files:

**Files to review**:
- [FILE 1]
- [FILE 2]

**Focus area**:
- [ ] Authentication & Authorization
- [ ] Data access (tenant isolation)
- [ ] Input validation
- [ ] JWT handling
- [ ] Secret management
- [ ] SQL injection
- [ ] XSS vectors

---

Security checklist to apply:

### Authentication
- [ ] All sensitive endpoints protected with `require_permission()`
- [ ] JWT signature validated correctly
- [ ] JWT expiry enforced
- [ ] Refresh token rotation on use

### Multi-Tenancy (Critical)
- [ ] Every query filters by tenant_id from JWT (not from request body)
- [ ] tenant_id never accepted as user-supplied input for data lookups
- [ ] No cross-tenant data leakage possible

### Input Validation
- [ ] Pydantic v2 models validate all inputs strictly
- [ ] Zod schemas validate all frontend form inputs
- [ ] File upload limits enforced (if applicable)
- [ ] No user-provided values used in raw string interpolation

### Secrets
- [ ] No hardcoded credentials in code
- [ ] All secrets sourced from environment variables
- [ ] JWT secret is long enough (≥64 chars) and is environment-specific

### API Security
- [ ] CORS origins are restricted (not *)
- [ ] Rate limiting in place on auth endpoints
- [ ] No sensitive data in URL parameters (use POST body)
- [ ] Error messages don't leak internal details

Provide findings organized by: Critical / High / Medium / Low.
