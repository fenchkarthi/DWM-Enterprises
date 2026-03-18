# Prompt Template: New Shared Component

## Use when building a reusable component for `src/components/shared/`.

---

Build a new shared component for the DWM frontend.

**Component name**: [ComponentName]
**File**: src/components/shared/[ComponentName].tsx

**What it renders**: [DESCRIBE WHAT THE COMPONENT SHOWS]

**Props**:
```typescript
interface [ComponentName]Props {
  [propName]: [type]; // [purpose]
}
```

**Variants / states to support**:
- [STATE 1]
- [STATE 2]

---

Generate:
1. `src/components/shared/[ComponentName].tsx` — fully implemented component
2. Export it from `src/components/shared/index.ts`

Use Tailwind CSS + shadcn/ui primitives only. No inline styles.
Make it composable and accessible (ARIA attributes where needed).
