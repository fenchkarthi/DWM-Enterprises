# Prompt Template: Fix UI Issue (Frontend)

## Use when a React component has a bug or visual issue.

---

I have a UI bug in the DWM frontend.

**Component**: [ComponentName] at `src/features/[feature]/[File].tsx`
**Route**: /[path]

**Issue**:
[DESCRIBE THE PROBLEM]

**Steps to reproduce**:
1. [STEP]
2. [STEP]

**Expected**: [WHAT SHOULD HAPPEN]
**Actual**: [WHAT HAPPENS]

**Console error** (if any):
```
[PASTE ERROR]
```

---

Please:
1. Identify the root cause
2. Fix in the minimal set of files
3. No regressions to other components
4. Follow CODING_STANDARDS.md
