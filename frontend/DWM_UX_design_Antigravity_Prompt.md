# ╔══════════════════════════════════════════════════════════════════════╗

# ║ DWM — COMPLETE UI/UX REDESIGN PROMPT ║

# ║ Exact replication of Figma prototype screenshots ║

# ║ For Antigravity · FastAPI 4-Service Backend Compatible ║

# ╚══════════════════════════════════════════════════════════════════════╝

## ▸ PRIME DIRECTIVE

Rebuild the **DWM** (DWM Platform) React frontend from scratch
with a UI that **exactly matches the Figma prototype screenshots provided**.
This is a pixel-faithful enterprise SaaS application — clean, data-dense,
professional. Every screen, layout, component, and interaction described
below must be implemented completely.

All data goes through `src/services/api/` — zero direct fetch() in components.
Mock data using faker-js until FastAPI backend is connected.
Backend API base: `VITE_API_BASE_URL` environment variable.

---

## ══════════════════════════════════════════════════

## SECTION 1 — EXACT TECH STACK

## ══════════════════════════════════════════════════

```
Framework    : React 18 + TypeScript (strict)
Build        : Vite
Styling      : Tailwind CSS v3 + shadcn/ui
State        : Zustand + TanStack Query v5
Routing      : React Router v6
Forms        : React Hook Form + Zod
Charts       : Recharts
Tables       : TanStack Table v8
Canvas       : @xyflow/react (PFC Designer)
Drag & Drop  : @dnd-kit/core
Icons        : Lucide React only
Toasts       : Sonner
Fonts        : Inter (primary), JetBrains Mono (code/data)
Animation    : Tailwind animate
Mock Data    : faker-js (deterministic seed)
```

---

## ══════════════════════════════════════════════════

## SECTION 2 — DESIGN SYSTEM (FROM SCREENSHOTS)

## ══════════════════════════════════════════════════

### 2.1 Colors

```typescript
// tailwind.config.ts
extend: {
  colors: {

    // Sidebar (always dark, same in light and dark mode)
    sidebar: {
      bg:       '#0F172A',   // near-black
      hover:    '#1E293B',   // hover state
      active:   '#1E3A5F',   // active/selected item (dark blue tint)
      border:   '#1E293B',   // sidebar divider
      text:     '#94A3B8',   // inactive nav text
      textActive:'#F1F5F9',  // active nav text
      section:  '#475569',   // section header label (ORGANIZATION, STANDARDS)
    },

    // Main content
    page:     '#F8FAFC',     // page background (very light gray)
    card:     '#FFFFFF',     // card/panel background
    border:   '#E2E8F0',     // default border
    borderHover: '#CBD5E1',  // hover border

    // Brand / Primary
    primary:  '#2563EB',     // blue-600 — primary buttons, links
    primaryHover: '#1D4ED8', // blue-700

    // Status badge colors (exact from screenshots)
    status: {
      effective:   { bg: '#ECFDF5', text: '#065F46', border: '#A7F3D0' },
      submitted:   { bg: '#EFF6FF', text: '#1D4ED8', border: '#BFDBFE' },
      underReview: { bg: '#FFFBEB', text: '#92400E', border: '#FDE68A' },
      approved:    { bg: '#F0FDF4', text: '#166534', border: '#BBF7D0' },
      draft:       { bg: '#F8FAFC', text: '#475569', border: '#CBD5E1' },
      superseded:  { bg: '#FFF7ED', text: '#C2410C', border: '#FED7AA' },
      retired:     { bg: '#FEF2F2', text: '#991B1B', border: '#FECACA' },
      active:      { bg: '#ECFDF5', text: '#065F46', border: '#A7F3D0' },
      inactive:    { bg: '#F8FAFC', text: '#64748B', border: '#E2E8F0' },
      expiring:    { bg: '#FFFBEB', text: '#92400E', border: '#FDE68A' },
      onLeave:     { bg: '#F5F3FF', text: '#6D28D9', border: '#DDD6FE' },
    },

    // Object type badge colors (exact from screenshots)
    type: {
      sop:       { bg: '#EFF6FF', text: '#1D4ED8' },   // blue
      pfc:       { bg: '#EFF6FF', text: '#1D4ED8' },   // blue
      rolesheet: { bg: '#FDF4FF', text: '#7E22CE' },   // purple
      measure:   { bg: '#F0FDF4', text: '#166534' },   // green
      process:   { bg: '#F0FDF4', text: '#166534' },   // green
      position:  { bg: '#EFF6FF', text: '#1D4ED8' },   // blue
      assignment:{ bg: '#FFF7ED', text: '#C2410C' },   // orange
      person:    { bg: '#F0FDF4', text: '#166534' },   // green
      kpi:       { bg: '#EFF6FF', text: '#1D4ED8' },   // blue
      mp:        { bg: '#F0FDFA', text: '#0F766E' },   // teal
      mop:       { bg: '#F5F3FF', text: '#6D28D9' },   // purple
      cp:        { bg: '#FFF7ED', text: '#C2410C' },   // orange
    },

    // Audit action colors (from Audit & History screenshot)
    action: {
      approved:      '#16A34A',  // green
      created:       '#2563EB',  // blue
      updated:       '#D97706',  // amber
      published:     '#0891B2',  // cyan
      linked:        '#7C3AED',  // purple
      resolved:      '#16A34A',  // green
      submitted:     '#2563EB',  // blue
      rejected:      '#DC2626',  // red
      deactivated:   '#64748B',  // gray
      versionCreated:'#2563EB',  // blue
    },

    // Criticality (from Process Registry)
    criticality: {
      critical:  '#DC2626',  // red text
      high:      '#D97706',  // amber text
      medium:    '#2563EB',  // blue text
      low:       '#16A34A',  // green text
    },

    // Resolution status (from screenshots)
    resolution: {
      resolved:    { text: '#16A34A', dot: '#22C55E' },
      notResolved: { text: '#D97706', dot: '#F59E0B' },
      gap:         { text: '#DC2626', dot: '#EF4444' },
      invalidCtx:  { text: '#7C3AED', dot: '#8B5CF6' },
    },
  },
}
```

### 2.2 Typography

```
Font Family: Inter (weights 400/500/600)
Mono Font: JetBrains Mono (for codes, IDs, technical values)

Page title:     22px / 600 weight / text-slate-900
Section title:  15px / 600 weight / text-slate-800
Table header:   11px / 600 weight / text-slate-500 / UPPERCASE / tracking-wide
Table cell:     13px / 400 weight / text-slate-700
Code/ID:        12px / JetBrains Mono / text-slate-500
Caption:        11px / 400 weight / text-slate-400
Metric number:  28-36px / 700 weight (dashboard big numbers)
Metric label:   11px / 500 weight / UPPERCASE / text-slate-500
Badge text:     11px / 600 weight
Button text:    13px / 500 weight
Nav item:       13px / 500 weight
Nav section:    10px / 700 weight / UPPERCASE / letter-spacing: 0.08em
```

### 2.3 Spacing & Layout

```
Sidebar width:    240px expanded, 56px collapsed
TopBar height:    52px
Context bar:      36px (the chip row below topbar)
Page padding:     20px left/right, 16px top/bottom
Card border-radius: 8px
Badge border-radius: 4px (pill shape: 9999px for status badges)
Table row height: 44px
Preview panel:    320px fixed right side
Table cell padding: 10px 12px
Section gap:      16px
```

### 2.4 Shadows

```
Card:   box-shadow: 0 1px 3px 0 rgb(0 0 0 / 0.06), 0 1px 2px -1px rgb(0 0 0 / 0.06)
Dropdown: box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1)
Modal: box-shadow: 0 20px 25px -5px rgb(0 0 0 / 0.1)
```

---

## ══════════════════════════════════════════════════

## SECTION 3 — APP SHELL (EXACT FROM SCREENSHOTS)

## ══════════════════════════════════════════════════

### 3.1 Sidebar

**Background**: #0F172A (stays dark in light and dark mode)
**Width**: 240px (expanded), 56px (collapsed icon-only)
**Border right**: 1px solid #1E293B

**Top section:**

```
[D] DWM Platform
    DAILY WORK MGMT
```

Avatar circle "D" in brand blue (24px), app name in white 14px/600, subtitle in slate-400 10px.

**Navigation sections** (exact labels from screenshots):

```
MAIN
  📊  Dashboard              /dashboard

ORGANIZATION
  🏢  Organization           /organization
  👤  Positions              /positions
  📋  Role Sheets            /role-sheets
  👥  People                 /people
  🔗  Assignments            /assignments    [badge: count]

STANDARDS
  ⚙️   Processes              /processes
  📐  Standardization        /standardization
  📈  Measures               /measures

GOVERNANCE
  🏛️   Governance             /governance     [badge: count]
  🔔  Notifications          /notifications  [badge: count]
  📜  Audit                  /audit

SYSTEM
  ⚙️   Administration         /admin
```

**Section headers**: 10px, 700 weight, UPPERCASE, #475569, letter-spacing 0.08em, padding 16px 12px 4px.

**Nav item styles:**

- Default: 13px, #94A3B8, padding 6px 12px, rounded-md, flex items-center gap-2.5
- Hover: bg #1E293B, text #F1F5F9
- Active: bg #1E3A5F (dark blue tint), text #F1F5F9, border-left 2px solid #3B82F6

**Badges on nav items:**

- Red circle badge (numbers like "3", "8", "4")
- 16px circle, 10px text, white on red background #EF4444
- Float right aligned in nav item

**Bottom of sidebar:**

```
[RK] Ravi Kumar
     Process Owner
```

Avatar 32px circle with initials (colored), name 13px/500 white, role 11px #94A3B8.

---

### 3.2 TopBar (52px height)

**Left side**: Page title (22px, 600 weight, text-slate-900)
**Right side** (left to right):

1. Search bar: "Search processes, SOPs, positions..." — 260px wide, gray bg, border, rounded-md, 13px placeholder
2. Approvals button: "[📋 8 Approvals]" — blue bg #2563EB, white text, 13px, rounded-md, count shown
3. Notification bell icon: Lucide Bell, 20px, with red badge showing unread count
4. User avatar: Initials circle (32px), name text (13px/500), role text (11px, slate-400)

All items separated by consistent spacing, vertically centered.

---

### 3.3 Context Bar (36px, below TopBar)

```
Context:  [Site: Chennai ▼]  [Dept: Assembly ▼]  [Line: Line 1 ▼]  [Shift: Day ▼]
```

**Style:**

- "Context:" label: 12px, slate-500
- Each chip: pill shape (border-radius 9999px), border #E2E8F0, bg white, padding 4px 10px
- Chip text: 12px, slate-600, includes selected value + dropdown arrow
- On click: opens dropdown with options (Line 1/Line 2/Line 3 in Image 5)
- Chips influence all list views and ownership resolution across the app
- Context stored in Zustand `context.store.ts`

---

## ══════════════════════════════════════════════════

## SECTION 4 — SHARED COMPONENTS

## ══════════════════════════════════════════════════

### 4.1 StatusBadge

```tsx
// Rounded pill, border, bg, text — from status color map
// Sizes: sm (10px/3px padding), md (11px/4px padding), lg (12px/6px padding)
// Variants exact from screenshots:
// "Effective" = green | "Submitted" = blue | "Under Review" = amber
// "Approved" = green | "Draft" = gray outline | "Active" = green
// "Expiring" = amber | "On Leave" = purple | "Inactive" = gray
<StatusBadge status="Effective" />
<StatusBadge status="Under Review" />
<StatusBadge status="Submitted" />
```

### 4.2 TypeBadge

```tsx
// Small colored text badge for object types
// From screenshots: SOP (blue), ROLE SHEET (purple), PFC (blue),
// MEASURE (green), PROCESS (green), POSITION (blue), KPI (blue), MP (teal)
// Style: 10px, 600 weight, bg+text from type color map, padding 2px 6px, rounded
<TypeBadge type="SOP" />
<TypeBadge type="ROLE SHEET" />
<TypeBadge type="MEASURE" />
```

### 4.3 CriticalityText

```tsx
// Colored text (no background) for criticality
// Critical = red, High = amber, Medium = blue, Low = green
// 13px, 500 weight
<CriticalityText level="Critical" />
```

### 4.4 ResolutionStatus

```tsx
// Shows ownership resolution state with colored dot + text
// "Resolved" = green dot + green text
// "Not Resolved" = amber dot + amber text (with ⚠ icon)
// "Ownership Gap" = red dot + red text
<ResolutionStatus status="Resolved" />
<ResolutionStatus status="Not Resolved" />
```

### 4.5 UserAvatar

```tsx
// Circle with initials, colored background
// Sizes: sm (24px/11px text), md (32px/13px), lg (40px/16px), xl (64px/24px)
// Color derived deterministically from name string
// Optional: show name text next to avatar
<UserAvatar name="Ravi Kumar" size="md" showName />
```

### 4.6 MetricCard

```tsx
// Used in dashboard 4-card row
// Props: icon, label, value, description, color variant
// Layout: icon top-left, large number center, label small top, description small bottom
// Colors: blue (approvals), red (gaps), teal (SOPs), amber (assignments)
<MetricCard
  icon={<FileCheck />}
  label="PENDING APPROVALS"
  value={8}
  description="Awaiting your action"
  color="blue"
/>
```

### 4.7 OwnershipCard

```tsx
// Compact version used in process/SOP/measure detail panels
// Shows: OWNER POSITION label + position name | RESPONSIBLE PERSON label + person name
// "Resolved" green badge or "Not Resolved" amber text
// Used in Approval Inbox right panel (Image 2)
```

### 4.8 ActionBadge

```tsx
// Colored action verbs for audit log (from Image 13)
// APPROVED=green, CREATED=blue, UPDATED=amber, PUBLISHED=cyan
// LINKED=purple, RESOLVED=green, SUBMITTED=blue, REJECTED=red
// DEACTIVATED=gray, VERSION CREATED=blue
// Style: 11px/600, no background, just colored text
<ActionBadge action="APPROVED" />
<ActionBadge action="REJECTED" />
```

### 4.9 PreviewPanel

```tsx
// RIGHT-SIDE PREVIEW PANEL — appears when table row selected
// 320px fixed width, slides in from right
// Used in: Processes, People, Positions, Measures pages
// White bg, left border #E2E8F0, padding 16px
// Has action buttons at bottom (blue primary + gray secondary)
// Scrollable content area
```

### 4.10 DataTable

```tsx
// Reusable table component using TanStack Table
// Header row: bg slate-50, border-b, uppercase labels, 11px/600
// Data rows: hover bg slate-50, border-b #F1F5F9
// Selected row: bg blue-50, border-left 2px solid #3B82F6
// Sticky header, sortable columns
// Empty state with icon + message
// Loading: skeleton rows
```

---

## ══════════════════════════════════════════════════

## SECTION 5 — ALL SCREENS (PIXEL-EXACT)

## ══════════════════════════════════════════════════

### SCREEN 1: DASHBOARD (`/dashboard`)

**Exact match: Images 11 and 12**

**Metric Cards Row** (4 cards equally spaced):

```
[📋 icon]  PENDING APPROVALS    [⚠ icon]  OWNERSHIP GAPS
           8                              5
           Awaiting your action           Critical positions

[📖 icon]  ACTIVE SOPS          [⏰ icon]  EXPIRING ASSIGNMENTS
           247                            3
           Published & effective          Within 7 days
```

Card style: white bg, 1px border, rounded-lg, padding 20px. Icon colored per type. Number: 32px/700. Label: 11px/500/uppercase/slate-500. Description: 11px/slate-400.

**Main content: 2-column layout (left 60% + right 40%)**

**LEFT: Pending Approvals table**
Header row: "📋 Pending Approvals 6" with count badge + "View All →" link right-aligned.
Table columns: ID / TYPE | TITLE | SUBMITTED BY | STEP | DUE | STATUS

- ID/TYPE column: shows ID in mono font (e.g. APR-2026-001) and TYPE badge below
- TITLE: 13px/500 text
- SUBMITTED BY: UserAvatar circle (24px) + name
- STEP: plain text "Reviewer" / "Approver"
- DUE: 📅 icon + date (MM-DD format)
- STATUS: StatusBadge ("Under Review" amber / "Submitted" blue)

Type badges visible in rows: SOP (blue), ROLE SHEET (purple), PFC (blue), MEASURE (green), PROCESS (green)

**LEFT BOTTOM: Ownership Gaps section**
Header: "⚠ Ownership Gaps 5" with count + "Resolve All →" link
Each gap row:

- Red bullet dot left
- Bold position name (e.g. "Quality Inspector") — red text
- Context below: "Chennai / QC Department · Line 1 / Day Shift" — 11px/slate-400
- "No active assignment" in red text
- Right: red badge showing affected count (e.g. "3 affected")
  Separator line between rows.

**RIGHT: Recent Activity feed**
Header: "Recent Activity" + "All Events →" link

Activity items (vertical list with timeline dots):
Each item:

- Colored circle dot (green/blue/amber/purple) — size 8px
- Event description: bold title first line (e.g. "SOP Approved"), subtitle (e.g. "Welding Process SOP v1.2")
- Actor + timestamp: "Suresh Babu · Today 09:45" in 11px/slate-400

Event types with specific colors:

- SOP Approved: green dot
- Position Created: blue dot
- Assignment Updated: amber dot
- PFC Published: blue dot
- Measure Linked: purple dot
- Ownership Gap Resolved: green dot

**RIGHT BOTTOM: Draft Standards table**
Header: "📝 Draft Standards 12" + "All Drafts →" link
Columns: TYPE badge | TITLE | VER. | OWNER | MODIFIED
Compact rows, no borders between rows (just slight separator).

---

### SCREEN 2: ORGANIZATION (`/organization`)

**Exact match: Image 10**

**Action buttons top-right**: [✏️ Edit Unit] outline + [+ Create Org Unit] blue primary

**Two-panel layout:**

**LEFT PANEL (340px): Org Hierarchy**
Header: "Org Hierarchy" + [Expand All] button (text, right-aligned)

Tree structure with indentation (16px per level):

```
📁 AcmeMfg Enterprise    Enterprise    3
  📁 India Region        Region        3
    🏭 Chennai Site      Site    ← selected (highlighted blue bg)    4
      🏗️ Assembly Department  Dept  3
           🔩 Assembly Line 1   Team
           🔩 Assembly Line 2   Team
           🔩 Assembly Line 3   Team
      🔍 Quality Control    Dept  2
      🔧 Maintenance        Dept  1
      📦 Logistics          Dept  1
    🏭 Mumbai Site       Site        3
    🏭 Pune Site         Site        2
```

Node structure: indent + icon + name + type pill (small, colored) + child count (slate-400, right-aligned)
Selected node: blue-50 background, border-left 2px solid #3B82F6
Collapse/expand chevron on hover for parent nodes.

**RIGHT PANEL: Selected unit detail**

**Header card** (blue gradient bg when selected — from screenshot the header shows "Chennai Site" with blue bg):

- Bold unit name: "Chennai Site"
- Code + type: "ACME-CHN · Site" in smaller text
- "Active" status badge — top right
- [Edit Unit] button

**Info row** (4 fields in columns):

```
TYPE          EFFECTIVE FROM    EFFECTIVE TO    CHILD UNITS
Site          2020-01-01        Ongoing         4
```

Labels: 11px/uppercase/slate-500. Values: 13px/500/slate-700.

**Head / Ownership section card:**
Two-column layout:

```
OWNER POSITION         RESPONSIBLE PERSON
Site Head              👤 Anand Raj

CONTEXT
📍 Chennai Site

[Resolved ✓] (green badge)
```

**Child Units table:**
Columns: CODE | NAME | TYPE (colored badge) | HEAD | STATUS badge
Each row shows child org unit with its type colored (Department = blue/teal badge).

---

### SCREEN 3: POSITIONS (`/positions`)

**Exact match: Image 9**

**Page**: Position Catalog
**Subtitle**: "Manage all positions, role sheets, and ownership capabilities"
**Action buttons**: [✏️ Edit] [Deactivate] [+ Create Position] blue primary

**Filter bar**: [🔍 Search positions...] | [All ▼ scope dropdown] | [All Status ▼]
**Count**: "10 positions" right-aligned in slate-400

**Main table + right preview panel (320px)**

**Table columns:**

```
CODE | POSITION NAME | SCOPE | ORG UNIT | REPORTS TO | CAN OWN | CAN REVIEW | CAN APPROVE | STATUS
```

- CODE: monospace 12px, slate-500
- POSITION NAME: 13px/500, slate-800
- SCOPE: small text "Department" / "Team" / "Site" in slate-500
- ORG UNIT: text
- REPORTS TO: text
- CAN OWN / CAN REVIEW / CAN APPROVE: check circle icon (green ✓) or empty dash
- STATUS: StatusBadge ("Active" green / "Inactive" gray)

Selected row highlighted (blue-50 bg).

**Right preview panel (visible when row selected):**

```
Production Supervisor                [Effective badge right]
PS-001 · Department scope

[Can Own] [Can Review] [Can Approve]   ← blue capability pills

Active   ← status badge

ORG UNIT
Assembly Department

REPORTS TO
Dept Head – Assembly

SCOPE TYPE
Department

[Role Sheets: 2]  [Assignments: 1]
[Linked Processes: 8]  [Linked Measures: 12]

OWNERSHIP STATUS
● Production Supervisor        ← green dot
  Ravi Kumar

[View Role Sheet] blue button
[View Assignments] text link
```

Capability pills ("Can Own", "Can Review", "Can Approve"): blue bg light, blue text, small rounded.
Stat cards: 2x2 grid, each shows count (large) + label below.

---

### SCREEN 4: ROLE SHEETS (`/role-sheets` and `/role-sheets/:id`)

**Exact match: Image 8**

**Page title**: Role Sheet Editor
**Detail page header section:**

```
📄 Production Supervisor Role Sheet   [Submitted badge]   v3.0 · Position Level
   RS-POS-001 · 31 responsibilities · Position: Production Supervisor

                                    [Save Draft]  [Submit for Approval ▶]
```

**Tabs** (horizontal tab bar):
Purpose | **Responsibilities** | Process Refs | Measure Refs | Authority | Competencies | Inheritance | History

**Responsibilities tab** (from screenshot):
Header row: "Responsibilities 31" (count badge) + "+ Add Row" button (right)

Collapsible sections (each with expand/collapse chevron):

```
▼ Process Ownership  2
▼ Quality  2         ← expanded showing rows
▼ People  2
▼ Governance  2
```

When expanded, shows table with columns:

```
RESPONSIBILITY                              SOURCE        OVERRIDE    EFFECTIVE RESULT
Ensure first-pass yield ≥98% on all lines  Inherited     > 97.5%     Ensure first-pass yield ≥97.5%  ← blue link
Conduct daily quality walkthrough          Position Level  —          Conduct daily quality walkthrough ← blue link
```

- RESPONSIBILITY: 13px text
- SOURCE: small pill badge ("Inherited" = gray, "Position Level" = blue)
- OVERRIDE: if overridden shows override value, else "—" dash
- EFFECTIVE RESULT: blue text (clickable link style)

Section headers: 13px/600, slate-700, left-aligned, collapsible.
Rows: 40px height, border-bottom #F1F5F9, hover bg slate-50.

---

### SCREEN 5: PEOPLE DIRECTORY (`/people`)

**Exact match: Image 7**

**Page title**: People Directory
**Action buttons**: [Import] outline | [+ Add Person] blue
**Filter bar**: [🔍 Search people...] | [All ▼ type] | [All ▼ status]
**Count**: "12 records"

**Site dropdown** (from Image 7 shows dropdown open):
Chennai ✓ (selected)
Mumbai
Pune

**Table + Right preview panel:**

**Table columns:**

```
EMP CODE | NAME | EMAIL | HOME ORG | TYPE | ASSIGNMENTS | STATUS
```

- EMP CODE: monospace, slate-400 (EMP-1001, EMP-1002...)
- NAME: UserAvatar (24px circle with initials) + name text (13px/500)
- EMAIL: 📧 icon + email link (blue, underline on hover)
- HOME ORG: location text
- TYPE: "Full-time" / "Contract" / "Temporary" plain text
- ASSIGNMENTS: number (right-aligned in column)
- STATUS: StatusBadge ("Active"=green, "Inactive"=gray, "On Leave"=purple)

Row hover: slate-50 bg.
Selected row: blue-50 bg.

**Right preview panel:**

```
[RK]  ← large avatar (48px) centered at top

Ravi Kumar
EMP-1001

[Active badge] [Full-time badge]

📧 ravi.kumar@acmemfg.com
🏢 Chennai / Assembly / Line 1

[Active Assignments: 2]  [Employment Type: Full-time]
← 2-column stat grid

ℹ️ Click "View Assignments" to see all active and
   historical position assignments for this person.
← blue info box with rounded corners

[View Assignments]   [Edit Person]
                     ← secondary outline button
[View Effective Responsibilities]
← text link
```

Avatar: large colored circle (48px), centered, initials text 20px.
Info box: blue-50 bg, blue-200 border, blue text, rounded-md, 12px text.
Action buttons: primary blue full-width, secondary outline below, text link below that.

---

### SCREEN 6: ASSIGNMENTS (`/assignments`)

**Exact match: Image 6**

**Page title**: Assignment Console
**Subtitle**: "Assign people to positions..."
**Action button**: [+ New Assignment] blue, top-right

**Three-panel layout:**

**PANEL 1 — LEFT (220px): People list**
Header: "People"
Search: [🔍 Search people...]

List rows (each person):

```
[RK] Ravi Kumar      2  ← assignment count badge (blue circle)
     EMP-1001
[PN] Priya Nair      1
     EMP-1002
[AR] Anand Raj       3
     EMP-1003
...
```

Avatar 32px + name + EMP code (11px, slate-400) + count badge right.
Selected person: blue-50 bg, border-left 2px blue.

**PANEL 2 — MIDDLE (flexible): Assignment table**
Header: "Assignments — Ravi Kumar 2" (name of selected person, count badge)

**Table columns:**

```
POSITION | TYPE | CONTEXT | PRIMARY | EFFECTIVE FROM | EFFECTIVE TO | STATUS
```

- POSITION: position name + code below in slate-400
- TYPE: "Primary" / "Secondary" plain text
- CONTEXT: "Chennai / Assembly / Line 1 / Day" condensed text
- PRIMARY: "[Primary]" green badge or "—" dash
- EFFECTIVE FROM: date with 📅 icon
- EFFECTIVE TO: date, shows amber warning if expiring (⚠ + amber date text)
- STATUS: "[Active]" green badge or "[Expiring]" amber badge

**PANEL 3 — RIGHT (320px): Assignment Details form**

Header: "Assignment Details"
Subtext: "Fill in all required fields marked with \*"

Amber warning box (from screenshot):

```
⚠ Overlap check will run on save. Verify
  context is unique for Primary assignments.
```

Amber-50 bg, amber-200 border, amber-800 text, rounded, 12px text.

Form fields (all labeled above input):

```
PERSON *
[Ravi Kumar        ]  ← read-only text when pre-filled

POSITION *
[Select position... ▼]

ASSIGNMENT TYPE *
[Primary ▼]

EFFECTIVE FROM *
[03/12/2026  📅]

EFFECTIVE TO
[mm/dd/yyyy  📅]

CONTEXT (CONFIGURED DIMENSIONS)
SITE *
[Chennai ▼]

DEPARTMENT
[Assembly ▼]

LINE
[Select... ▼]
```

Form labels: 11px/600/uppercase/slate-500.
Inputs: 13px, border #E2E8F0, rounded-md, 34px height, focus ring blue.
Required asterisk: red.

---

### SCREEN 7: PROCESS REGISTRY (`/processes`)

**Exact match: Image 5**

**Page title**: Process Registry
**Subtitle**: "Create, manage, and link all business processes"
**Action buttons**: [🔍 Filter] outline | [+ Create Process] blue

**Filter bar**: [🔍 Search process code or name...] | [All ▼] | count text

Line dropdown open (from screenshot):
Line 1 ✓
Line 2
Line 3

**Table + Right preview panel (320px):**

**Table columns:**

```
CODE | PROCESS NAME | OWNER POSITION | RESOLVED OWNER | CATEGORY | CRITICALITY | SOPS | STATUS
```

- CODE: monospace 12px, slate-400 (P-ASM-001, P-QC-001...)
- PROCESS NAME: 13px/500 name + 11px category text below in slate-400
- OWNER POSITION: plain text
- RESOLVED OWNER: person name (if resolved) OR "⚠ Not Resolved" amber text with warning icon
- CATEGORY: small colored badge ("Manufacturing"=blue, "Quality"=teal, "Maintenance"=amber, "Logistics"=gray, "Safety"=red)
- CRITICALITY: colored text only (Critical=red, High=amber, Medium=blue)
- SOPS: number right-aligned
- STATUS: StatusBadge

"Not Resolved" rows: amber warning icon + amber text for resolved owner cell.

**Right preview panel (when row selected):**

```
Final Assembly Operation              [Effective ✓]
P-ASM-001 · Manufacturing

[Overview] [Pfcs] [Sops] [Measures] [Hi...]
← tab bar within preview panel

OWNER POSITION           RESPONSIBLE PERSON
Production Supervisor    👤 Ravi Kumar

CONTEXT
📍 Chennai / Assembly

[Resolved ✓]  ← green pill badge

CRITICALITY
Critical  ← red text

LAST MODIFIED
2026-02-15

[📐 2 PFCs]  [📄 5 SOPs]  [📈 8 Measures]
← 3 stat chips in a row

[Open PFC Designer]  ← blue full-width button
[View Linked SOPs]   ← text link centered
```

Stat chips: small bordered chips with icon + count + label.
The mini tabs inside preview panel: 11px text, active tab underlined.

---

### SCREEN 8: STANDARDIZATION HUB (`/standardization`)

**Exact match: Image 4**

**Page title**: Standardization
**Subtitle**: "Central hub for processes, PFCs, SOPs, measures, and governance"

**Feature Cards Grid** (2 rows × 4 cards):

```
Row 1:
[📐 Process Registry]    [🔀 PFC Designer]     [📄 SOP Library]      [📝 Drafts]
Create and manage        Build and edit         Browse all Standard   Standards waiting
business processes       process flow charts    Operating Procedures  for submission

Row 2:
[✅ Approvals]           [⚖️ Version Compare]   [🔍 Impact Analysis]  [📋 Version History]
Pending governance       Side-by-side diff of   Downstream effects    Full version lineage
review items             any two object versions of proposed changes  of governed objects
```

Each card: white bg, 1px border, rounded-lg, hover shadow, padding 20px, cursor pointer → navigate.
Icon: colored (each has distinct color), 24px.
Title: 14px/600, slate-800.
Description: 12px, slate-500, 2 lines.

**Standardization Chain breadcrumb:**

```
Standardization Chain:  Process → PFC → SOP → Step → Measure
                                                ↑ click to navigate
```

"Standardization Chain:" label in 12px/slate-500.
Chain items: blue link text, arrows in slate-300.
"Click any link to navigate" hint text right-aligned.

**Recently Modified SOPs table:**
Header: "📄 Recently Modified SOPs" + "View Library →" link
Columns: CODE | TITLE | PROCESS | VERSION | LAST MODIFIED | STATUS badge
Rows: compact, 40px height.

---

### SCREEN 9: MEASURES FRAMEWORK (`/measures`)

**Exact match: Image 3**

**Page title**: Measures Framework
**Subtitle**: "Framework v1.3"

**LEFT SIDEBAR (200px):** Internal nav within Measures page

```
BROWSE
  📊 Measures Library        ← active
  📐 Measure Designer

MANAGE
  🎯 Targets
  🔗 Relationships
  📈 Graph Explorer
  👤 Ownership Matrix  [3 gaps]  ← orange badge

GOVERNANCE
  ✅ Approvals  [2]  ← orange badge
  📋 Versions
  🔍 Impact Analysis

STATS
  Total          8
  Active         6
  Owner Gaps     5  ← red count
  Active Targets 10

+ New Measure  ← text link at very bottom
```

**MAIN CONTENT AREA (flexible):**

Filter row:

```
[🔍 Search code, name, owner...]  [All Types ▼]  [All Status ▼]  [All Criticality ▼]
                                                      8 of 8 measures    [+ Create Measure]
```

Summary stat pills (below filters):

```
[📊 8 Total Measures]  [✓ 6 Active]  [⚠ 5 Ownership Gaps]  [⏳ 1 In Progress]
```

Pill style: bg-slate-50, border, rounded-full, 12px text, icon + text inline.
Gaps pill: red-50 bg, red border, red icon.

**Main table + RIGHT DETAIL PANEL (280px):**

**Table columns:**

```
CODE | MEASURE NAME | TYPE | OWNER POSITION | RESOLUTION | UOM | FREQUENCY | CRITICALITY | STATUS | LINKS | TARGET | ACTIONS
```

- CODE: monospace (KP1-001, MP-001, MOP-001, CP-001)
- MEASURE NAME: name bold + formula/description below in slate-400 (truncated with "...")
- TYPE: TypeBadge (KPI=blue, MP=teal, MOP=purple, CP=orange)
- OWNER POSITION: plain text
- RESOLUTION: colored dot + status text:
  - "● Ownership Gap" = red dot + red text
  - "● Resolved" = green dot + green text
  - "● Invalid Context" = purple dot + purple text
- UOM: unit text (%, minutes, Nm)
- FREQUENCY: "Daily" / "Real-time" / "Monthly"
- CRITICALITY: "Critical" red / "High" amber / "Medium" blue
- STATUS: StatusBadge (Effective/Approved/Draft)
- LINKS: count number
- TARGET: ◯ icon (circle target indicator)
- ACTIONS: Open icon + Share icon (on row hover)

**RIGHT DETAIL PANEL (when row selected):**

```
KP1-001  [KPI badge]
First Pass Yield
[Effective v1.2]

🔴 Ownership Gap     ← red text
   QC Manager · Ravi Kumar

Criticality    Critical
Source Type    Calculated
Frequency      Daily
Unit           %
Last Modified  2026-01-15

Active Target
98 %           ← large number
All Sites · Standard

[4 Links] [3 Targets] [3 Versions]
← row of 3 stat blocks

Ratio of units passing first-time inspection without
rework or scrap. Measured d...
← description text truncated

[Open in Designer]     ← blue full-width button
[View in Graph Explorer] ← text link
```

Ownership Gap in panel: red-50 bg box with red dot, position name, person name.
Large target value: 28px/700, below "Active Target" 11px/uppercase label.
Stat blocks: border-b row with 3 equal columns, each: count (16px/600) + label (10px, slate-400).

---

### SCREEN 10: GOVERNANCE / APPROVAL INBOX (`/governance`)

**Exact match: Image 2**

**Page title**: Approval Inbox
**Subtitle**: "Review, approve, reject, or request changes on submitted governance objects"

**Filters top-right**: [All Severity ▼] [All Types ▼]

**Two-panel layout:**

**LEFT PANEL (300px): Pending Tasks list**
Header: "⭕ Pending Tasks 6" (red circle icon)

Task list items (each ~72px tall):

```
┌────────────────────────────────────────┐
│ [SOP badge]  Assembly Line Setup Rev 2.1  [Under Review badge]
│ APR-2026-001 · Reviewer step
│ 📅 Due 03-15 · by Priya Nair
└────────────────────────────────────────┘
```

- Selected item: amber/orange left border (3px), very slight amber-50 bg tint
- Type badge: small colored pill (SOP/ROLE SHEET/PFC/MEASURE/PROCESS)
- Title: 13px/500, slate-800
- ID + step: 11px, slate-400
- Due date: 11px, slate-400, with calendar icon

Task items in order (from screenshot):

1. SOP — Assembly Line Setup Rev 2.1 (Under Review) — selected
2. ROLE SHEET — Production Supervisor... (Submitted)
3. PFC — Engine Assembly Process... (Under Review)
4. MEASURE — First Pass Yield KPI (Submitted)
5. SOP — Quality Checkpoint SOP v1.3 (Submitted)
6. PROCESS — Incoming Goods Receiving... (Submitted)

**RIGHT PANEL: Detail review (flexible width)**
Header row:

```
[SOP badge]  Assembly Line Setup Rev 2.1                [● High Severity]  [Under Review badge]
APR-2026-001 · Submitted by Priya Nair on 2026-03-10 · Step: Reviewer
```

**Collapsible sections (each starts collapsed/open):**

**Section 1: Ownership Summary**

```
◯ Ownership Summary
┌─────────────────────────────────────────────────────────────┐
│ OWNER POSITION              RESPONSIBLE PERSON               │
│ Quality Inspector           ⚠ Not Resolved  ← amber text    │
└─────────────────────────────────────────────────────────────┘
```

Border card, 2-column, labels uppercase 10px/slate-400.

**Section 2: Change Summary**

```
◯ Change Summary
Step 3 – Condition Inspection
Updated acceptance criteria reference from QC-STD-010 to QC-STD-012  ← amber diff line

Step 2 – Physical Count
Add inbound measurement... [truncated]
```

Changed lines: amber-50 bg with amber-200 left border (diff style).
Step labels: 11px/600/slate-500 above each change.

**Section 3: Validation Summary**

```
⚠ Validation Summary
⚠ Step 3 evidence requirement added – verify downstream impact on reporting systems
```

Amber bg, amber border, warning icon.

**Section 4: Downstream Impact**

```
⭕ Downstream Impact                              1 Blocking →  red badge
● [MEASURE badge]  Torque Compliance Rate                      Blocking
                   Update measurement method
```

Blocking badge: red bg, white text "Blocking", right-aligned.
Impact row: object type badge + name + description + severity tag right.

**Comment area:**

```
COMMENT / REASON
┌────────────────────────────────────────────────────────┐
│ Add comment or reason for your decision...             │
│                                                        │
└────────────────────────────────────────────────────────┘
```

Textarea, full width, ~80px height, placeholder text.

**Action buttons row (bottom, right-aligned):**

```
[✓ Approve]  ←  green bg, white text
[↩ Request Changes]  ← amber outline, amber text
[⊗ Reject]  ← red outline, red text

Due: 2026-03-15  ← slate-400 text, far right
```

Approve: green filled (#16A34A bg). Request Changes: amber border + text. Reject: red border + text.
All buttons: 13px, padding 8px 16px, rounded-md.

---

### SCREEN 11: NOTIFICATIONS (`/notifications`)

**Exact match: Image 1**

**Page title**: Notifications

This page shows same dashboard content BUT with "Notifications" as title.
Shows same 4 metric cards + same 2-panel layout.

**Additional bottom section: Draft Standards table**

```
📝 Draft Standards  12                          All Drafts →

TYPE    TITLE                              VER.   OWNER      MODIFIED
SOP     Incoming Material Inspection SOP  v1.0   Meena S.   03-11
PFC     Packaging Process Flow Chart      v2.1   Anand R.   03-10
ROLE SHEET  Warehouse Supervisor Role Sheet  v1.0  Priya N.  03-09
```

Columns: TYPE badge | TITLE | VER. (monospace) | OWNER | MODIFIED

---

### SCREEN 12: AUDIT & HISTORY (`/audit`)

**Exact match: Image 13**

**Page title**: Audit & History
**Subtitle**: "Full traceability of all platform changes, approvals, and events"
**Action button**: [↓ Export] outline, top-right

**Tabs**: Change Log | Approval History | Event History | Version History

**Filter row** (below tabs):

```
[🔍 Search actor, object ID, or title...]  [All ▼ type]  [All ▼ action]  [mm/dd/yyyy 📅] → [mm/dd/yyyy 📅]
                                                                                    12 events (right-aligned)
```

**Change Log table:**

**Columns:**

```
TIMESTAMP | ACTOR | ACTION | OBJECT TYPE | OBJECT ID | OBJECT / SUMMARY | OLD VALUE | NEW VALUE | REASON
```

Row data (exact from screenshot):

```
2026-03-12    [SB] Suresh Babu    APPROVED      SOP          SOP-002   Welding Process SOP v1.2           —          Status: Approved    Compliant with QMS standards
09:41:23

2026-03-12    [A]  Admin          CREATED       POSITION     POS-010   Senior Process Engineer            —          —                   —
09:12:05

2026-03-12    [HA] HR Admin       UPDATED       ASSIGNMENT   ASN-001   Ravi Kumar → Prod. Supervisor      Eff To:    Eff To:             —
08:55:11                                                                                                   2026-06-30  2027-12-31

2026-03-11    [DK] Deepa Krishnan PUBLISHED     PFC          PFC-001   Final Assembly PFC v2.0            —          Status: Effective   —
17:30:00

2026-03-11    [AR] Anand Raj      LINKED        MEASURE      R-003     Cycle Time MP → Assembly SOP       —          Linked to SOP-002   —
16:05:33

2026-03-11    [OA] Org Admin      RESOLVED      GAP          GAP-006   QC Inspector / Chennai L2          —          Assignment created: ASN-008  —
14:20:18

2026-03-10    [RK] Ravi Kumar     SUBMITTED     SOP          SOP-003   Assembly Line Setup SOP v2.1       —          Status: Submitted   Ready for review
11:15:40

2026-03-09    [MS] Meena Sundaram REJECTED      SOP          SOP-005   Maintenance Procedure Rev 2        Status:    —                   Missing step 4 evidence
15:22:00                                                                                               Under Review

2026-03-08    [A]  Admin          DEACTIVATED   PERSON       PER-012   Nisha Menon                        Status:    Status: Inactive    —
10:00:00                                                                                               Active

2026-03-07    [PN] Priya Nair     CREATED       SOP          SOP-005   Preventive Maintenance Checklist S... —        —                   —
09:30:45

2026-03-06    [AR] Anand Raj      VERSION CREATED PFC        PFC-001   Final Assembly PFC v2.1            —          New version v2.1 created from v2.0  —
08:45:00
```

**Cell styling:**

- TIMESTAMP: 11px monospace, slate-500, 2 lines (date + time)
- ACTOR: UserAvatar 24px + name text
- ACTION: ActionBadge colored text (no background):
  - APPROVED = #16A34A green
  - CREATED = #2563EB blue
  - UPDATED = #D97706 amber
  - PUBLISHED = #0891B2 cyan
  - LINKED = #7C3AED purple
  - RESOLVED = #16A34A green
  - SUBMITTED = #2563EB blue
  - REJECTED = #DC2626 red
  - DEACTIVATED = #64748B gray
  - VERSION CREATED = #2563EB blue
- OBJECT TYPE: TypeBadge (SOP=blue, POSITION=blue, ASSIGNMENT=orange, PFC=blue, MEASURE=green, GAP=amber, PERSON=slate)
- OBJECT ID: monospace 11px, slate-400
- OLD VALUE: 12px, red-600 if showing status change (e.g., "Status: Under Review")
- NEW VALUE: 12px, green-600 if new/improved (e.g., "Status: Approved")

---

### SCREEN 13: ADMINISTRATION (`/admin`)

**Exact match: Image 12**

Shows same dashboard layout/content as Dashboard page.
"Administration" as page title.
Same 4 metric cards, same approval table, same recent activity, same ownership gaps.
This is the admin's view of the same central dashboard data.

Full admin panel tabs (accessible from Administration):

- System Health
- User Management
- Context Configuration
- Governance Policies
- Tenant Configuration

(Dashboard-like content is the default landing view)

---

## ══════════════════════════════════════════════════

## SECTION 6 — GLOBAL INTERACTIONS

## ══════════════════════════════════════════════════

### 6.1 Context Selector Dropdowns

Every context chip (Site/Dept/Line/Shift) opens a dropdown on click:

- White bg, border, rounded-md, shadow-md
- List items: 13px, padding 8px 12px, hover bg slate-50
- Selected item: check ✓ icon right, blue text
- Clicking item updates global context store, refetches all filtered data

### 6.2 Table Row Selection → Preview Panel

On any data table with a right preview panel:

- Click row → preview panel slides in from right (200ms ease transition)
- Selected row: bg-blue-50, border-left 2px solid #3B82F6
- Preview panel: 320px fixed, white bg, left border #E2E8F0, overflow-y auto
- Escape key or clicking elsewhere closes preview panel

### 6.3 Global Search

Search bar in TopBar:

- Click → expands or shows dropdown
- Searches: processes, SOPs, positions, people, measures (debounced 300ms)
- Results grouped by type with TypeBadge icons
- Keyboard: ↑↓ to navigate, Enter to select, Esc to close

### 6.4 Approval Badge Button

"8 Approvals" button in TopBar:

- Shows count dynamically from API
- Click → navigates to `/governance`
- Updates count every 30 seconds via TanStack Query refetch

---

## ══════════════════════════════════════════════════

## SECTION 7 — API SERVICE LAYER

## ══════════════════════════════════════════════════

All API calls go through typed service files in `src/services/api/`.
Switch from mock to real backend by setting `VITE_USE_MOCK=false`.

### Backend Endpoints (4-service FastAPI)

```
CORE SERVICE     http://localhost:8001/api/v1/
  auth/          login, logout, refresh
  organization/  units, tree, heads
  positions/     list, detail, resolve-owner
  role-sheets/   list, detail, responsibilities
  people/        list, detail
  assignments/   list, detail, resolve-owner
  config/        tenant, dimensions

STANDARDS SERVICE  http://localhost:8002/api/v1/
  processes/       list, detail, lineage
  standardization/ pfcs, sops, steps, versions, attachments
  measures/        list, detail, targets, links, entries

GOVERNANCE SERVICE  http://localhost:8004/api/v1/
  governance/      approvals, steps/decide, revisions, impact
  audit/           events, changes, versions
  notifications/   list, mark-read

OPERATIONS SERVICE  http://localhost:8003/api/v1/
  kpi-entries/     bulk, dashboard
  cadence/         meetings, close, signoffs
  abnormalities/   list, detail, advance, corrective-actions
```

### Standard Response Shape

```typescript
interface ApiResponse<T> {
  success: boolean;
  data: T | null;
  errors: { code: string; message: string; field?: string }[];
  meta: { requestId: string; timestamp: string; total?: number };
}
```

---

## ══════════════════════════════════════════════════

## SECTION 8 — MOCK DATA SEED

## ══════════════════════════════════════════════════

Seed `src/services/mock/seed.ts` with realistic data:

```
Tenant: "AcmeMfg Enterprise" (ACME)
Sites: Chennai (active, selected default), Mumbai, Pune
Departments per site: Assembly, Quality Control, Maintenance, Logistics
Lines: Line 1, Line 2, Line 3 per Assembly dept
Shifts: Day, Night

Users (6 roles):
  - Ravi Kumar (EMP-1001) — Process Owner (default logged-in user)
  - Priya Nair (EMP-1002) — Standard Author
  - Anand Raj (EMP-1003) — Reviewer/Approver
  - Deepa Krishnan (EMP-1004) — ORG_ADMIN
  - Suresh Babu (EMP-1005) — REVIEWER_APPROVER
  - Meena Sundaram (EMP-1006) — ORG_ADMIN
  - Ramesh Pillai (EMP-1007) — OPERATOR
  - Kiran Varma (EMP-1008) — STANDARD_AUTHOR
  - Arun Sekar (EMP-1009) — PROCESS_OWNER
  - Lakshmi Iyer (EMP-1010) — OPERATOR (On Leave)
  - Vikram Sharma (EMP-1011) — ORG_ADMIN
  - Nisha Menon (EMP-1012) — Inactive

Positions (10):
  PS-001 Production Supervisor (Assembly Dept, can_own, can_review, can_approve)
  PS-002 Quality Inspector (QC, can_review)
  PS-003 Process Engineer (Chennai Site)
  PS-004 Shift Supervisor (Assembly L1)
  PS-005 Maintenance Lead (Maintenance, can_own)
  PS-006 Safety Officer (Chennai Site)
  PS-007 QC Manager (QC, can_own, can_review, can_approve)
  PS-008 Logistics Lead (Logistics, inactive)
  PS-009 Line Supervisor – Line 1 (Assembly L1)
  PS-010 Senior Process Engineer (Chennai Site, can_own, can_review)

Processes (9):
  P-ASM-001 Final Assembly Operation (Manufacturing, Critical, Effective, 5 SOPs)
  P-ASM-002 Sub-Assembly Preparation (Manufacturing, High, Effective, 3 SOPs)
  P-QC-001  In-Process Quality Inspection (Quality, Critical, Effective, 4 SOPs)
  P-QC-002  Final Quality Acceptance (Quality, Critical, Draft, 1 SOP)
  P-MNT-001 Preventive Maintenance Cycle (Maintenance, High, Approved, 3 SOPs)
  P-LOG-001 Incoming Goods Receiving (Logistics, Medium, Effective, 2 SOPs) - NOT RESOLVED
  P-ASM-003 Engine Assembly Subassembly (Manufacturing, Critical, Effective, 6 SOPs)
  P-HSE-001 Hazard Identification & Control (Safety, Critical, Under Review, 2 SOPs)

SOPs (from Standardization screen):
  SOP-QC-001  Kit Verification SOP          v1.3 P-ASM-001 Effective
  SOP-ASM-001 Torque Fastener Application    v2.1 P-ASM-001 Under Review
  SOP-ASM-002 Assembly Line Setup SOP        v2.1 P-ASM-001 Submitted
  SOP-QC-002  Final Inspection and Release   v1.2 P-ASM-001 Effective
  SOP-MNT-001 Preventive Maintenance Checklist v1.0 P-MNT-001 Draft

Measures (8):
  KP1-001 First Pass Yield      KPI   QC Manager   Daily   Critical  Effective   4 links
  KP1-002 OEE                   KPI   Prod. Supvr  Daily   Critical  Effective   2 links
  MP-001  Cycle Time – Assembly  MP    Prod. Supvr  RT      High      Effective   2 links  INVALID CONTEXT
  MP-002  Torque Compliance Rate MP    QC Inspector Daily   Critical  Effective   2 links  GAP
  MOP-001 Kit Verification Lead  MOP   Shift Supvr  Daily   Medium    Approved    0 links  GAP
  CP-001  Fastener Torque Value  CP    QC Inspector RT      Critical  Effective   2 links
  KP1-003 Scrap Rate            KPI   QC Manager   Daily   High      Draft       0 links  GAP
  KP1-004 MTTR – Maintenance    KPI   Maint. Lead  Monthly High      Effective   0 links  GAP

Approvals (6 pending):
  APR-2026-001 SOP Assembly Line Setup Rev 2.1 (Reviewer, Priya Nair, 03-15, Under Review)
  APR-2026-002 ROLE SHEET Production Supervisor Role Sheet v3 (Approver, Anand Raj, 03-16, Submitted)
  APR-2026-003 PFC Engine Assembly Process Flow (Approver, Deepa Krishnan, 03-14, Under Review)
  APR-2026-004 MEASURE First Pass Yield KPI (Reviewer, Suresh Babu, 03-18, Submitted)
  APR-2026-005 SOP Quality Checkpoint SOP v1.3 (Reviewer, Meena Sundaram, 03-19, Submitted)
  APR-2026-006 PROCESS Incoming Goods Receiving Process (Approver, Ramesh Pillai, 03-20, Submitted)

Ownership Gaps (5 positions without active assignments)
Recent Activity (8 events as shown in Dashboard screenshot)
Audit Events (11 rows as shown in Audit screenshot)
```

All mock data deterministic using `faker.seed(12345)`.

---

## ══════════════════════════════════════════════════

## SECTION 9 — ROUTES

## ══════════════════════════════════════════════════

```typescript
// src/app/router.tsx
const routes = [
  { path: '/login',              element: <LoginPage /> },
  // Protected routes (wrapped in AuthGuard):
  { path: '/dashboard',          element: <Dashboard /> },
  { path: '/organization',       element: <OrganizationPage /> },
  { path: '/positions',          element: <PositionsPage /> },
  { path: '/role-sheets',        element: <RoleSheetsPage /> },
  { path: '/role-sheets/:id',    element: <RoleSheetEditor /> },
  { path: '/people',             element: <PeoplePage /> },
  { path: '/assignments',        element: <AssignmentConsolePage /> },
  { path: '/processes',          element: <ProcessRegistryPage /> },
  { path: '/standardization',    element: <StandardizationHub /> },
  { path: '/standardization/sop', element: <SOPLibrary /> },
  { path: '/standardization/sop/:id', element: <SOPEditor /> },
  { path: '/standardization/pfc/:id', element: <PFCDesigner /> },
  { path: '/measures',           element: <MeasuresFramework /> },
  { path: '/governance',         element: <ApprovalInbox /> },
  { path: '/notifications',      element: <NotificationsPage /> },
  { path: '/audit',              element: <AuditHistory /> },
  { path: '/admin',              element: <Administration /> },
  { path: '/',                   redirect: '/dashboard' },
]
```

---

## ══════════════════════════════════════════════════

## SECTION 10 — FILE STRUCTURE

## ══════════════════════════════════════════════════

```
src/
├── app/
│   ├── App.tsx
│   ├── router.tsx
│   └── providers.tsx
├── components/
│   ├── layout/
│   │   ├── AppShell.tsx         ← sidebar + topbar + context bar wrapper
│   │   ├── Sidebar.tsx          ← exact nav from screenshots
│   │   ├── TopBar.tsx           ← title + search + approvals + bell + user
│   │   └── ContextBar.tsx       ← chip selectors row
│   └── shared/
│       ├── StatusBadge.tsx
│       ├── TypeBadge.tsx
│       ├── CriticalityText.tsx
│       ├── ResolutionStatus.tsx
│       ├── UserAvatar.tsx
│       ├── MetricCard.tsx
│       ├── ActionBadge.tsx
│       ├── PreviewPanel.tsx
│       ├── DataTable.tsx
│       └── OwnershipCard.tsx
├── features/
│   ├── auth/
│   │   ├── LoginPage.tsx
│   │   └── auth.store.ts
│   ├── dashboard/
│   │   └── DashboardPage.tsx
│   ├── organization/
│   │   └── OrganizationPage.tsx
│   ├── positions/
│   │   └── PositionsPage.tsx
│   ├── role-sheets/
│   │   ├── RoleSheetsPage.tsx
│   │   └── RoleSheetEditor.tsx
│   ├── people/
│   │   └── PeoplePage.tsx
│   ├── assignments/
│   │   └── AssignmentConsolePage.tsx
│   ├── processes/
│   │   └── ProcessRegistryPage.tsx
│   ├── standardization/
│   │   ├── StandardizationHub.tsx
│   │   ├── SOPLibrary.tsx
│   │   ├── SOPEditor.tsx
│   │   └── PFCDesigner.tsx
│   ├── measures/
│   │   └── MeasuresFramework.tsx
│   ├── governance/
│   │   └── ApprovalInbox.tsx
│   ├── notifications/
│   │   └── NotificationsPage.tsx
│   ├── audit/
│   │   └── AuditHistory.tsx
│   └── admin/
│       └── Administration.tsx
├── services/
│   ├── api/
│   │   ├── client.ts
│   │   ├── auth.service.ts
│   │   ├── organization.service.ts
│   │   ├── position.service.ts
│   │   ├── roleSheet.service.ts
│   │   ├── person.service.ts
│   │   ├── assignment.service.ts
│   │   ├── process.service.ts
│   │   ├── sop.service.ts
│   │   ├── measure.service.ts
│   │   ├── governance.service.ts
│   │   ├── notification.service.ts
│   │   └── audit.service.ts
│   └── mock/
│       ├── seed.ts
│       └── mockDb.ts
├── stores/
│   ├── auth.store.ts
│   ├── context.store.ts         ← Site/Dept/Line/Shift global state
│   └── ui.store.ts
└── types/
    └── index.ts
```

---

## ══════════════════════════════════════════════════

## SECTION 11 — FINAL RULES

## ══════════════════════════════════════════════════

1. **Pixel-faithful**: Every layout, spacing, color, and typography must match the screenshots exactly.
2. **No placeholder pages**: Every route renders a complete, data-populated screen.
3. **Sidebar always dark**: #0F172A regardless of light/dark mode setting.
4. **Context bar on every page**: All 4 chips (Site/Dept/Line/Shift) appear on every page.
5. **Preview panels**: All list pages (Positions, People, Processes, Measures) show a 320px right panel when a row is clicked — no new page navigation.
6. **Mock data matches screenshots**: Use exact names, codes, and values from the screenshots (Ravi Kumar, Chennai Site, Assembly Dept, the specific approval IDs etc.)
7. **TypeBadges use exact colors**: From the color map above — do not use default badge colors.
8. **Tables are dense**: 44px row height, no extra whitespace, compact text.
9. **Monospace for codes**: All codes (EMP-1001, APR-2026-001, P-ASM-001, SOP-QC-001) use JetBrains Mono.
10. **All services through abstraction layer**: `src/services/api/` only. No direct fetch in components.
