# Service Map — DWM Platform

## Inter-Service Communication

Services communicate only via HTTP. No shared DB access across service boundaries.

| Caller Service | Calls | Why |
|---|---|---|
| Standards | Core `/positions/{id}` | Validate owner_position_id before saving SOP |
| Standards | Core `/org-units/{id}` | Validate org context for processes |
| Operations | Core `/positions/{id}` | Resolve assignment for KPI entry |
| Operations | Standards `/sops/{id}` | Link SOP to resolved abnormality |
| Governance | Core `/people/{id}` | Fetch approver name for notifications |
| Governance | Standards `/sops/{id}` | Impact analysis on SOP changes |
| Gateway | Core `/auth/validate` | Validate JWT on every request |

## Module Map

```
Core (8001)
├── auth/          → POST /auth/login, POST /auth/refresh, POST /auth/logout
├── organization/  → CRUD /org-units
├── positions/     → CRUD /positions, /role-sheets
├── people/        → CRUD /people
├── assignments/   → CRUD /assignments (position ↔ person links)
└── config/        → Tenant configuration

Standards (8002)
├── processes/     → CRUD /processes
├── pfc/           → CRUD /pfc-designs, /pfc-nodes, /pfc-edges
├── sop/           → CRUD /sops, /sop-steps, POST /sops/{id}/submit
└── measures/      → CRUD /measures, RAG calculation

Operations (8003)
├── kpi_entry/     → POST /kpi-entries, GET /kpi-entries (by period)
├── cadence/       → CRUD /cadence-sessions, /cadence-items
└── abnormalities/ → CRUD /abnormalities, /rca, /corrective-actions, PDCA steps

Governance (8004)
├── approvals/     → CRUD /approvals, POST /approvals/{id}/decide
├── revisions/     → GET /revisions (document history)
├── impact/        → POST /impact-analysis
├── audit/         → GET /audit-log (read-only)
└── notifications/ → GET /notifications, POST /notifications/{id}/read
```

## Event Flow

```
Operations raises Abnormality
  → event: ABNORMALITY_CREATED
  → Governance listens → creates AuditEvent
  → Notifications listens → creates notification for dept head

Standards submits SOP
  → event: SOP_SUBMITTED
  → Governance listens → creates ApprovalRequest
  → Notifications listens → notifies approver

Governance approves SOP
  → event: SOP_APPROVED
  → Standards listens → updates SOP status to APPROVED
  → Notifications listens → notifies SOP author
```
