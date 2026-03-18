# Database Schema — DWM Platform

## Conventions
Every table follows these rules:
- `id` — UUID primary key
- `tenant_id` — UUID, NOT NULL, FK to `tenants.id` (soft FK, no constraint)
- `created_at` — TIMESTAMPTZ, NOT NULL, DEFAULT NOW()
- `updated_at` — TIMESTAMPTZ, NOT NULL, DEFAULT NOW()
- `active_flag` — BOOLEAN, NOT NULL, DEFAULT TRUE (soft delete)
- `version_no` — INTEGER, NOT NULL, DEFAULT 1 (optimistic concurrency)

## Core Service Tables

```sql
-- Tenants
tenants (id, name, slug, plan, active_flag, created_at, updated_at)

-- Organization
org_units (id, tenant_id, code, name, parent_id, level, ...standard_cols)

-- Positions
positions (id, tenant_id, code, title, org_unit_id, level, ...standard_cols)
role_sheets (id, tenant_id, position_id, description, responsibilities, ...standard_cols)

-- People & Assignments
people (id, tenant_id, employee_id, full_name, email, ...standard_cols)
assignments (id, tenant_id, person_id, position_id, is_primary, effective_from, effective_to, ...standard_cols)
```

## Standards Service Tables

```sql
-- Processes
processes (id, tenant_id, code, name, owner_position_id, status, ...standard_cols)

-- PFC
pfc_designs (id, tenant_id, process_id, version, status, ...standard_cols)
pfc_nodes (id, tenant_id, pfc_id, node_type, label, position_x, position_y, ...standard_cols)
pfc_edges (id, tenant_id, pfc_id, source_node_id, target_node_id, label, ...standard_cols)

-- SOPs
sops (id, tenant_id, code, title, process_id, owner_position_id, language, criticality, status, effective_from, effective_to, ...standard_cols)
sop_steps (id, tenant_id, sop_id, step_number, title, description, responsible_position_id, evidence_requirement, critical_flag, safety_note, quality_note, timing_rule, ...standard_cols)

-- Measures
measures (id, tenant_id, code, name, process_id, owner_position_id, unit, frequency, target_value, red_threshold, amber_threshold, ...standard_cols)
```

## Operations Service Tables

```sql
-- KPI Entry
kpi_entries (id, tenant_id, measure_id, period_date, actual_value, target_value, rag_status, entered_by_person_id, ...standard_cols)

-- Daily Cadence
cadence_sessions (id, tenant_id, org_unit_id, session_date, status, facilitated_by_person_id, ...standard_cols)
cadence_items (id, tenant_id, session_id, item_type, reference_id, notes, status, ...standard_cols)

-- Abnormalities
abnormalities (id, tenant_id, reference_number, title, description, raised_by_person_id, org_unit_id, process_id, severity, status, ...standard_cols)
rca (id, tenant_id, abnormality_id, root_cause, contributing_factors, submitted_by_person_id, submitted_at, ...standard_cols)
corrective_actions (id, tenant_id, abnormality_id, pdca_stage, description, owner_position_id, due_date, status, completed_at, ...standard_cols)
```

## Governance Service Tables

```sql
-- Approvals
approval_requests (id, tenant_id, object_type, object_id, status, requested_by_person_id, approver_position_id, decision_at, comments, ...standard_cols)

-- Audit
audit_events (id, tenant_id, event_type, aggregate_type, aggregate_id, actor_person_id, old_state, new_state, occurred_at)

-- Events
domain_event_outbox (id, tenant_id, event_type, payload, published_at, status)
processed_events (id, event_source_id, handler_name, processed_at)

-- Notifications
notifications (id, tenant_id, recipient_person_id, type, title, body, reference_type, reference_id, read_at, ...standard_cols)
```

## Key Indexes
```sql
-- Every tenant-scoped table has:
CREATE INDEX idx_{table}_tenant ON {table}(tenant_id);
CREATE INDEX idx_{table}_tenant_active ON {table}(tenant_id, active_flag);

-- Key lookup indexes:
CREATE INDEX idx_assignments_position ON assignments(tenant_id, position_id, active_flag);
CREATE INDEX idx_kpi_entries_period ON kpi_entries(tenant_id, measure_id, period_date);
CREATE INDEX idx_abnormalities_status ON abnormalities(tenant_id, status, active_flag);
CREATE INDEX idx_audit_events_aggregate ON audit_events(tenant_id, aggregate_type, aggregate_id);
```
