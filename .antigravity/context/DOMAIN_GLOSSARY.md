# Domain Glossary — DWM Platform

## Core Concepts

| Term | Definition |
|------|------------|
| **DWM** | Daily Work Management — the methodology this platform implements |
| **Tenant** | A customer organization using the platform. All data is completely isolated by `tenant_id`. |
| **Position** | A role/seat in the org chart (e.g., "Shift Supervisor – Line A"). Owned by title, not person. |
| **Assignment** | The link between a Person and a Position for a date range. One position, many assignments over time. |
| **Person** | A human employee. Has no direct ownership of anything — only through Position. |
| **Ownership Resolution** | Algorithm that finds who currently "owns" an object: Position → Active Assignment → Person |
| **Standard Lifecycle** | DRAFT → SUBMITTED → APPROVED → EFFECTIVE → SUPERSEDED |
| **Governance Gate** | A required ApprovalRequest that must be APPROVED before an object becomes EFFECTIVE |
| **version_no** | Integer that increments on every update. Used for optimistic concurrency control. |
| **active_flag** | Boolean on every record. When false, the record is "soft deleted" and invisible to queries. |

## Process & Standards

| Term | Definition |
|------|------------|
| **Process** | A high-level business process (e.g., "Incoming Inspection"). Contains SOPs. |
| **SOP** | Standard Operating Procedure — step-by-step work instruction for a specific task |
| **PFC** | Process Flow Chart — visual flowchart defining a process with nodes and edges |
| **PFC Node** | A single step/decision in a PFC flowchart |
| **Measure** | A KPI definition — what to measure, target, frequency, and RAG thresholds |
| **RAG** | Red/Amber/Green — traffic light status for KPI performance |
| **Criticality** | Severity classification of a SOP: LOW / MEDIUM / HIGH / CRITICAL |
| **Evidence Requirement** | What a process step requires as proof of completion (e.g., photo, signature, scan) |

## Operations

| Term | Definition |
|------|------------|
| **Daily Cadence (DMC)** | Daily Management Cadence — structured daily review of KPIs and abnormalities |
| **KPI Entry** | Recording actual values against measure targets for a period |
| **Abnormality** | Any deviation from standard (defect, miss, near-miss). Follows PDCA resolution cycle. |
| **RCA** | Root Cause Analysis — formal analysis attached to an abnormality |
| **PDCA** | Plan-Do-Check-Act — the continuous improvement cycle used for corrective actions |
| **Corrective Action** | A specific action taken to resolve an abnormality (linked to PDCA stage) |

## Governance

| Term | Definition |
|------|------------|
| **ApprovalRequest** | Formal request for a governing authority to approve a state change |
| **Revision** | A new version of a document created when an EFFECTIVE document needs changes |
| **Impact Analysis** | Automated check of what else is affected when a Process or PFC changes |
| **Audit Event** | Immutable log record of every state-changing action (who, what, when, old/new state) |
| **Outbox Event** | Domain event written to the DB outbox table in the same transaction, for reliable messaging |

## Roles (L0–L4)

| Level | Role | Permissions Summary |
|-------|------|---------------------|
| L0 | Platform Admin | All access across all tenants |
| L1 | Tenant Admin | All access within their tenant |
| L2 | Department Head | Approve SOPs/Processes, manage dept KPIs |
| L3 | Team Lead / Process Owner | Author SOPs, own RCA, manage team KPIs |
| L4 | Operator | Record KPIs, raise abnormalities, read SOPs |

## Abbreviations

| Abbrev | Meaning |
|--------|---------|
| SOP | Standard Operating Procedure |
| PFC | Process Flow Chart |
| KPI | Key Performance Indicator |
| RAG | Red / Amber / Green |
| RCA | Root Cause Analysis |
| PDCA | Plan-Do-Check-Act |
| DMC | Daily Management Cadence |
| DWM | Daily Work Management |
| JWT | JSON Web Token |
| MR | Merge Request (GitLab terminology for Pull Request) |
