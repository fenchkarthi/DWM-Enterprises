# Event Model

> **Source Spec**: Domain event definitions for the DWM Platform outbox pattern.

## Event Types by Service

### Core Events
- `PERSON_CREATED` / `PERSON_UPDATED`
- `ASSIGNMENT_CREATED` / `ASSIGNMENT_ENDED`
- `POSITION_CREATED` / `POSITION_UPDATED`

### Standards Events
- `PROCESS_CREATED` / `PROCESS_UPDATED`
- `SOP_SUBMITTED` / `SOP_APPROVED` / `SOP_EFFECTIVE`
- `MEASURE_CREATED` / `MEASURE_UPDATED`

### Operations Events
- `ABNORMALITY_CREATED` / `ABNORMALITY_CLOSED`
- `KPI_ENTRY_CREATED`
- `RCA_SUBMITTED`
- `CORRECTIVE_ACTION_COMPLETED`

### Governance Events
- `APPROVAL_REQUESTED` / `APPROVAL_DECIDED`
- `AUDIT_EVENT_CREATED`

*This document is maintained by the team lead. See CODEOWNERS.*
