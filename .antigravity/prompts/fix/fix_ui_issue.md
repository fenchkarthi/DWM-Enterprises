# Prompt Template: Fix UI Issue

## Use when a React component has a visual bug, broken behavior, or state issue.

---

I have a UI bug in the DWM frontend.

**Component/Screen**: [COMPONENT_NAME] at `frontend/src/features/[feature]/[File].tsx`
**Route**: /[path]

**Issue description**:
[DESCRIBE THE PROBLEM — what is visible vs what should be visible]

**Steps to reproduce**:
1. Navigate to [route]
2. [action]
3. [observed result]

**Expected behavior**:
[WHAT SHOULD HAPPEN]

**Error in console** (if any):
```
[PASTE ERROR]
```

---

Please:
1. Identify what is causing this UI issue
2. Fix it in the relevant file(s)
3. Ensure the fix follows CODING_STANDARDS.md
4. Do not introduce any regressions to other components

Read these files before making changes:
- The affected component file
- Any related context files or custom hooks
- `frontend/src/services/api/[domain].service.ts` if data-related
