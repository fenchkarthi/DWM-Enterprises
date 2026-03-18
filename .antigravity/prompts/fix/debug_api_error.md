# Prompt Template: Debug API Error

## Use when an API endpoint is returning an unexpected error.

---

I have a bug in the [SERVICE_NAME] service.

**Endpoint**: [HTTP_METHOD] /api/v1/[PATH]
**Error**: [HTTP STATUS CODE] — [ERROR MESSAGE]

**Expected behavior**:
[WHAT SHOULD HAPPEN]

**Actual behavior**:
[WHAT IS HAPPENING]

**Stack trace** (if available):
```
[PASTE STACK TRACE]
```

**Request payload** (if applicable):
```json
{
  "[field]": "[value]"
}
```

---

Please:
1. Identify the root cause of the error
2. Fix the bug in the relevant file(s)
3. Ensure the fix follows CODING_STANDARDS.md
4. Add a test case that would catch this error in future

Files to investigate first:
- `backend/services/[service]/modules/[module]/service.py`
- `backend/services/[service]/modules/[module]/repository.py`
- `backend/services/[service]/modules/[module]/router.py`
