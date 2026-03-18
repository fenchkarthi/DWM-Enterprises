# Prompt Template: New UI Screen

## Use this when building a new page or major feature in the frontend.

---

Build a new screen in the DWM frontend.

**Screen name**: [SCREEN_NAME]
**Route**: /[path]
**File**: frontend/src/features/[feature]/[ScreenName].tsx

**User role(s) that access this screen**: [ROLES]
**Required permissions**: [permissions list]

**What it shows**: [DESCRIBE THE LAYOUT AND CONTENT]

**Data needed** (from which service):
- [ENDPOINT 1] from [SERVICE]
- [ENDPOINT 2] from [SERVICE]

**User actions**:
1. [ACTION 1] → calls [ENDPOINT]
2. [ACTION 2] → calls [ENDPOINT]

**Special components needed** (from shared):
- StatusBadge ✓/✗
- OwnershipCard ✓/✗
- ValidationPanel ✓/✗
- PermissionGate ✓/✗

---

Generate ALL of these completely:
1. Service file: `frontend/src/services/api/[domain].service.ts` — add API calls
2. Screen component: `frontend/src/features/[feature]/[ScreenName].tsx`
3. Any sub-components needed
4. Add route to `frontend/src/app/router.tsx`

Follow CODING_STANDARDS.md:
- Use TanStack Query for data fetching
- Show Skeleton loading state
- Show empty state illustration
- Handle error state with retry
- Wrap write actions in PermissionGate
- Use React Hook Form + Zod for all forms
