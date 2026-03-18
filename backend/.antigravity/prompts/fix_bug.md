# Prompt Template: Fix Backend Bug

## Use when a backend service has a bug.

---

There is a bug in the [SERVICE_NAME] service.

**Location**: backend/services/[service]/modules/[module]/[file].py
**Endpoint**: [HTTP_METHOD] /api/v1/[path]

**Error**: [STATUS CODE] — [MESSAGE]

**Stack trace**:
```
[PASTE STACK TRACE]
```

**Expected**: [WHAT SHOULD HAPPEN]

---

1. Identify root cause
2. Fix in minimal set of files
3. Add regression test in backend/tests/unit/
4. Follow CODING_STANDARDS.md
