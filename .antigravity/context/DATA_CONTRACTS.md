# Data Contracts — DWM Platform

## Common Wrappers

### ApiResponse (all endpoints return this)
```typescript
interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  error_code?: string;
  pagination?: {
    page: number;
    page_size: number;
    total: number;
    total_pages: number;
  };
}
```

### PaginatedRequest (query params for list endpoints)
```typescript
interface PaginatedRequest {
  page?: number;         // default 1
  page_size?: number;    // default 20, max 100
  search?: string;       // search term
  sort_by?: string;      // field name
  sort_dir?: "asc" | "desc";
}
```

---

## Core Service (port 8001)

### Organization
```typescript
interface OrgUnitResponse {
  id: string;
  tenant_id: string;
  code: string;
  name: string;
  parent_id: string | null;
  level: number;       // 0=Company, 1=Division, 2=Department, 3=Section
  active_flag: boolean;
  version_no: number;
  created_at: string;
  updated_at: string;
}
```

### Position
```typescript
interface PositionResponse {
  id: string;
  tenant_id: string;
  code: string;
  title: string;
  org_unit_id: string;
  level: "L0" | "L1" | "L2" | "L3" | "L4";
  active_flag: boolean;
  version_no: number;
}
```

### Person / Assignment
```typescript
interface PersonResponse {
  id: string;
  tenant_id: string;
  employee_id: string;
  full_name: string;
  email: string;
  active_flag: boolean;
}

interface AssignmentResponse {
  id: string;
  person_id: string;
  position_id: string;
  is_primary: boolean;
  effective_from: string;
  effective_to: string | null;
  active_flag: boolean;
}
```

---

## Standards Service (port 8002)

### Process
```typescript
interface ProcessResponse {
  id: string;
  tenant_id: string;
  code: string;
  name: string;
  owner_position_id: string;
  status: "DRAFT" | "SUBMITTED" | "APPROVED" | "EFFECTIVE" | "SUPERSEDED";
  version_no: number;
}
```

### SOP
```typescript
interface SOPResponse {
  id: string;
  tenant_id: string;
  code: string;
  title: string;
  process_id: string;
  owner_position_id: string;
  language: string;
  criticality: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  status: "DRAFT" | "SUBMITTED" | "APPROVED" | "EFFECTIVE" | "SUPERSEDED";
  effective_from: string | null;
  effective_to: string | null;
  version_no: number;
  steps: SOPStepResponse[];
}

interface SOPStepResponse {
  id: string;
  sop_id: string;
  step_number: number;
  title: string;
  description: string;
  responsible_position_id: string | null;
  evidence_requirement: string | null;
  critical_flag: boolean;
  safety_note: string | null;
  quality_note: string | null;
}
```

---

## Operations Service (port 8003)

### Abnormality
```typescript
interface AbnormalityResponse {
  id: string;
  tenant_id: string;
  reference_number: string;
  title: string;
  description: string;
  raised_by_person_id: string;
  org_unit_id: string;
  process_id: string | null;
  severity: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  status: "OPEN" | "OPEN_RCA" | "RCA_SUBMITTED" | "SOP_LINKED" | "CLOSED";
  rca: RCAResponse | null;
  corrective_actions: CorrectiveActionResponse[];
  version_no: number;
  created_at: string;
}
```

### KPI Entry
```typescript
interface KPIEntryResponse {
  id: string;
  measure_id: string;
  period_date: string;
  actual_value: number;
  target_value: number;
  rag_status: "RED" | "AMBER" | "GREEN";
  entered_by_person_id: string;
  version_no: number;
}
```

---

## Governance Service (port 8004)

### ApprovalRequest
```typescript
interface ApprovalRequestResponse {
  id: string;
  tenant_id: string;
  object_type: "SOP" | "PROCESS" | "MEASURE";
  object_id: string;
  status: "PENDING" | "APPROVED" | "REJECTED" | "WITHDRAWN";
  requested_by_person_id: string;
  approver_position_id: string;
  decision_at: string | null;
  comments: string | null;
  version_no: number;
}
```
