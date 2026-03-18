# Prompt Template: New Frontend Screen

## Use when building a new page or major feature in the DWM frontend.

---

Build a new screen in the DWM frontend.

**Screen name**: [SCREEN_NAME]
**Route**: /[path]
**File**: src/features/[feature]/[ScreenName].tsx

**User role(s) that access this screen**: [ROLES]
**Required permissions**: [permissions list]

**What it shows**: [DESCRIBE THE LAYOUT AND CONTENT]

**Data needed** (from which service/endpoint):
- [ENDPOINT 1] from [SERVICE]
- [ENDPOINT 2] from [SERVICE]

**User actions**:
1. [ACTION 1] → calls [ENDPOINT]
2. [ACTION 2] → calls [ENDPOINT]

---

Generate ALL of these completely:
1. `src/services/api/[domain].service.ts` — add API calls
2. `src/features/[feature]/[ScreenName].tsx` — main screen
3. Any sub-components needed
4. Add route to `src/app/router.tsx`

Follow CODING_STANDARDS.md strictly — TanStack Query, Skeleton, Zod, PermissionGate.
