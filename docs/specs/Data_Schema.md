----- START FILE: 08_Data_Schema.md -----
# Daily Work Management (DWM) Platform
## Data Schema

Version: 1.0
Architecture Style: Microservices
Scope: Core Platform – Standardization First

---

# 1. Purpose

This document defines the logical data schema for the DWM platform.

It covers:

- service-owned write model tables
- primary and foreign key relationships
- tenant isolation strategy
- lifecycle and versioning storage
- dependency and audit persistence
- indexing recommendations

This is a logical schema document intended for:

- solution architects
- database designers
- backend engineers
- integration teams
- QA engineers

Physical data types may vary by database engine, but the logical design should remain consistent.

---

# 2. Data Design Principles

## 2.1 Service-Owned Data

Each microservice owns its write model tables.

No microservice writes directly to another service’s tables.

---

## 2.2 Tenant Isolation

Every primary domain table must include:
- `tenant_id`

All unique constraints and major indexes must be tenant-aware unless explicitly global.

---

## 2.3 Soft Lifecycle + Effective Dating

Many business objects require:
- lifecycle state
- active flag
- effective from
- effective to

This allows historical traceability and controlled activation.

---

## 2.4 Versioning as First-Class Design

Standards and governed objects require:
- current state tables
- version snapshot tables
- revision linkage

---

## 2.5 Configuration-Driven Context

Context dimensions are flexible, so schema should not hard-code too many tenant-specific dimensions directly into all tables where extensibility is needed.

Use:
- direct context columns where operationally common
- context mapping tables where flexibility is required

---

# 3. Schema by Service Boundary

---

# 4. Identity & Access Service Schema

Note:
Authentication may be delegated to external IdP. The local service may keep authorization and tenant access references only.

## 4.1 user_account
Columns:
- user_account_id PK
- tenant_id
- external_identity_id
- username
- email
- status
- created_at
- updated_at

Indexes:
- IX_user_account_tenant_username
- IX_user_account_tenant_email

---

## 4.2 user_role
Columns:
- user_role_id PK
- tenant_id
- user_account_id FK -> user_account.user_account_id
- role_code
- active_flag
- created_at

Indexes:
- IX_user_role_tenant_user
- IX_user_role_tenant_role

---

# 5. Organization Service Schema

## 5.1 organization_unit
Columns:
- org_unit_id PK
- tenant_id
- org_unit_code
- org_unit_name
- org_unit_type
- parent_org_unit_id FK -> organization_unit.org_unit_id NULL
- site_reference_id NULL
- active_flag
- effective_from
- effective_to
- created_at
- updated_at

Unique:
- UQ_organization_unit_tenant_code (tenant_id, org_unit_code)

Indexes:
- IX_organization_unit_tenant_parent
- IX_organization_unit_tenant_type
- IX_organization_unit_tenant_active

Notes:
Supports enterprise/site/plant/department/team hierarchy.

---

## 5.2 organization_head
Columns:
- organization_head_id PK
- tenant_id
- org_unit_id FK -> organization_unit.org_unit_id
- person_id
- role_type
- effective_from
- effective_to
- active_flag
- created_at

Indexes:
- IX_organization_head_tenant_org
- IX_organization_head_tenant_person

---

# 6. Role & Assignment Service Schema

## 6.1 position
Columns:
- position_id PK
- tenant_id
- position_code
- position_name
- position_scope_type
- org_unit_id FK -> organization_unit.org_unit_id NULL
- reports_to_position_id FK -> position.position_id NULL
- position_level
- can_own_process_flag
- can_review_flag
- can_approve_flag
- can_audit_flag
- active_flag
- created_at
- updated_at

Unique:
- UQ_position_tenant_code (tenant_id, position_code)

Indexes:
- IX_position_tenant_org
- IX_position_tenant_scope
- IX_position_tenant_active
- IX_position_tenant_reports_to

Position scope types:
- GLOBAL_TEMPLATE
- LOCAL

---

## 6.2 role_sheet
Columns:
- role_sheet_id PK
- tenant_id
- role_sheet_level
- parent_role_sheet_id FK -> role_sheet.role_sheet_id NULL
- linked_position_id FK -> position.position_id NULL
- linked_org_unit_id FK -> organization_unit.org_unit_id NULL
- purpose
- authority_matrix_json
- competency_requirements_json
- version_no
- status
- effective_from
- effective_to
- active_flag
- created_at
- updated_at

Indexes:
- IX_role_sheet_tenant_level
- IX_role_sheet_tenant_position
- IX_role_sheet_tenant_org
- IX_role_sheet_tenant_status

Notes:
Role sheet levels:
- ENTERPRISE
- SITE
- DEPARTMENT
- POSITION

---

## 6.3 role_sheet_responsibility
Columns:
- role_sheet_responsibility_id PK
- tenant_id
- role_sheet_id FK -> role_sheet.role_sheet_id
- responsibility_type
- responsibility_text
- display_order
- active_flag
- created_at

Indexes:
- IX_role_sheet_responsibility_tenant_role_sheet

Responsibility types may include:
- GENERAL
- PROCESS
- STANDARD
- MEASURE
- AUDIT
- TRAINING

---

## 6.4 role_sheet_process_ref
Columns:
- role_sheet_process_ref_id PK
- tenant_id
- role_sheet_id FK -> role_sheet.role_sheet_id
- process_id
- relationship_type
- active_flag
- created_at

Indexes:
- IX_role_sheet_process_ref_tenant_role_sheet
- IX_role_sheet_process_ref_tenant_process

Relationship types:
- OWNER
- PARTICIPANT
- REVIEWER
- APPROVER

---

## 6.5 role_sheet_measure_ref
Columns:
- role_sheet_measure_ref_id PK
- tenant_id
- role_sheet_id FK -> role_sheet.role_sheet_id
- measure_id
- relationship_type
- active_flag
- created_at

Indexes:
- IX_role_sheet_measure_ref_tenant_role_sheet
- IX_role_sheet_measure_ref_tenant_measure

---

## 6.6 person
Columns:
- person_id PK
- tenant_id
- employee_code
- full_name
- email
- employment_type
- home_org_unit_id FK -> organization_unit.org_unit_id NULL
- status
- joined_on
- separated_on
- created_at
- updated_at

Unique:
- UQ_person_tenant_employee_code (tenant_id, employee_code)

Indexes:
- IX_person_tenant_email
- IX_person_tenant_org
- IX_person_tenant_status

Employment types:
- EMPLOYEE
- CONTRACTOR
- TEMPORARY

---

## 6.7 assignment
Columns:
- assignment_id PK
- tenant_id
- person_id FK -> person.person_id
- position_id FK -> position.position_id
- assignment_type
- primary_flag
- effective_from
- effective_to
- status
- created_at
- updated_at

Indexes:
- IX_assignment_tenant_person
- IX_assignment_tenant_position
- IX_assignment_tenant_status
- IX_assignment_tenant_effective_dates

Assignment types:
- PERMANENT
- TEMPORARY
- ACTING
- DELEGATED

---

## 6.8 assignment_context
Columns:
- assignment_context_id PK
- tenant_id
- assignment_id FK -> assignment.assignment_id
- context_dimension
- context_value
- active_flag
- created_at

Indexes:
- IX_assignment_context_tenant_assignment
- IX_assignment_context_tenant_dimension_value

Notes:
Flexible context representation.
Examples:
- dimension=siteId, value=SITE-CHN
- dimension=lineId, value=LINE-01

---

## 6.9 responsibility_overlay
Columns:
- overlay_id PK
- tenant_id
- assignment_id FK -> assignment.assignment_id
- object_type
- object_id
- override_type
- field_path
- old_value_json
- new_value_json
- reason_code
- effective_from
- effective_to
- status
- created_at
- updated_at

Indexes:
- IX_overlay_tenant_assignment
- IX_overlay_tenant_object
- IX_overlay_tenant_status

Object types may include:
- ROLE_PROFILE
- PROCESS
- SOP
- MEASURE
- AUTHORITY

Override types:
- ADD
- REMOVE
- MODIFY

---

## 6.10 delegation
Columns:
- delegation_id PK
- tenant_id
- source_person_id FK -> person.person_id
- delegate_person_id FK -> person.person_id
- source_position_id FK -> position.position_id
- delegated_scope_json
- effective_from
- effective_to
- status
- created_at
- updated_at

Indexes:
- IX_delegation_tenant_source_person
- IX_delegation_tenant_delegate_person
- IX_delegation_tenant_position
- IX_delegation_tenant_status

---

# 7. Process Registry Service Schema

## 7.1 process
Columns:
- process_id PK
- tenant_id
- process_code
- process_name
- description
- owner_position_id
- criticality
- process_category
- status
- applicable_scope_json
- effective_from
- effective_to
- created_at
- updated_at

Unique:
- UQ_process_tenant_code (tenant_id, process_code)

Indexes:
- IX_process_tenant_owner_position
- IX_process_tenant_category
- IX_process_tenant_status
- IX_process_tenant_criticality

Criticality:
- LOW
- MEDIUM
- HIGH
- CRITICAL

---

## 7.2 subprocess
Columns:
- subprocess_id PK
- tenant_id
- process_id FK -> process.process_id
- parent_subprocess_id FK -> subprocess.subprocess_id NULL
- subprocess_code
- subprocess_name
- description
- active_flag
- created_at

Indexes:
- IX_subprocess_tenant_process
- IX_subprocess_tenant_parent

---

## 7.3 process_participant
Columns:
- process_participant_id PK
- tenant_id
- process_id FK -> process.process_id
- participant_position_id
- participant_role_type
- active_flag
- created_at

Indexes:
- IX_process_participant_tenant_process
- IX_process_participant_tenant_position

Participant role types:
- PARTICIPANT
- REVIEWER
- APPROVER
- BACKUP_OWNER
- AUDITOR

---

## 7.4 process_dependency
Columns:
- process_dependency_id PK
- tenant_id
- process_id FK -> process.process_id
- depends_on_process_id FK -> process.process_id
- dependency_type
- active_flag
- created_at

Indexes:
- IX_process_dependency_tenant_process
- IX_process_dependency_tenant_depends_on

Dependency types:
- INPUT
- OUTPUT
- SUPPORT
- SEQUENTIAL

---

# 8. Standardization Service Schema

Option A is adopted:
PFC + SOP + Versioning are contained in one Standardization Service.

## 8.1 pfc
Columns:
- pfc_id PK
- tenant_id
- process_id FK -> process.process_id
- pfc_name
- owner_position_id
- version_no
- status
- diagram_version_hash
- effective_from
- effective_to
- created_at
- updated_at

Indexes:
- IX_pfc_tenant_process
- IX_pfc_tenant_owner_position
- IX_pfc_tenant_status
- IX_pfc_tenant_version

---

## 8.2 pfc_node
Columns:
- pfc_node_id PK
- tenant_id
- pfc_id FK -> pfc.pfc_id
- node_type
- node_code
- node_name
- responsible_position_id
- critical_flag
- exception_flag
- rework_flag
- metadata_json
- created_at
- updated_at

Indexes:
- IX_pfc_node_tenant_pfc
- IX_pfc_node_tenant_type
- IX_pfc_node_tenant_responsible_position

Node types:
- START
- END
- ACTIVITY
- DECISION
- HANDOFF
- INSPECTION
- REWORK
- ESCALATION
- EXCEPTION
- EXTERNAL_INTERFACE

---

## 8.3 pfc_connector
Columns:
- pfc_connector_id PK
- tenant_id
- pfc_id FK -> pfc.pfc_id
- from_node_id FK -> pfc_node.pfc_node_id
- to_node_id FK -> pfc_node.pfc_node_id
- connector_type
- condition_expression
- created_at

Indexes:
- IX_pfc_connector_tenant_pfc
- IX_pfc_connector_tenant_from
- IX_pfc_connector_tenant_to

Connector types:
- SEQUENTIAL
- CONDITIONAL
- EXCEPTION_PATH
- REWORK_PATH

---

## 8.4 sop
Columns:
- sop_id PK
- tenant_id
- process_id FK -> process.process_id
- pfc_id FK -> pfc.pfc_id NULL
- sop_code
- sop_title
- owner_position_id
- reviewer_position_id
- approver_position_id
- version_no
- status
- change_summary
- effective_from
- effective_to
- created_at
- updated_at

Unique:
- UQ_sop_tenant_code (tenant_id, sop_code)

Indexes:
- IX_sop_tenant_process
- IX_sop_tenant_pfc
- IX_sop_tenant_owner_position
- IX_sop_tenant_status
- IX_sop_tenant_version

---

## 8.5 sop_step
Columns:
- sop_step_id PK
- tenant_id
- sop_id FK -> sop.sop_id
- pfc_node_id FK -> pfc_node.pfc_node_id NULL
- sequence_no
- step_title
- step_description
- responsible_position_id
- input_definition_json
- output_definition_json
- evidence_requirement_json
- safety_note
- quality_note
- timing_rule
- conditional_expression
- active_flag
- created_at
- updated_at

Indexes:
- IX_sop_step_tenant_sop
- IX_sop_step_tenant_sequence
- IX_sop_step_tenant_pfc_node
- IX_sop_step_tenant_responsible_position

Unique recommendation:
- UQ_sop_step_tenant_sop_sequence (tenant_id, sop_id, sequence_no)

---

## 8.6 standard_attachment
Columns:
- attachment_id PK
- tenant_id
- object_type
- object_id
- file_name
- mime_type
- storage_reference
- file_size_bytes
- version_no
- active_flag
- created_at

Indexes:
- IX_standard_attachment_tenant_object
- IX_standard_attachment_tenant_file_name

Object types:
- PFC
- SOP
- SOP_STEP

---

## 8.7 standard_version
Columns:
- standard_version_id PK
- tenant_id
- object_type
- object_id
- version_no
- snapshot_json
- status
- revision_reason_type
- revision_reason_text
- source_version_id NULL
- created_by
- created_at
- approved_by
- approved_at
- activated_at
- superseded_at

Indexes:
- IX_standard_version_tenant_object
- IX_standard_version_tenant_status
- IX_standard_version_tenant_version

Status:
- DRAFT
- SUBMITTED
- APPROVED
- EFFECTIVE
- SUPERSEDED
- RETIRED

---

## 8.8 standard_dependency_ref
Columns:
- standard_dependency_ref_id PK
- tenant_id
- source_object_type
- source_object_id
- target_object_type
- target_object_id
- dependency_type
- active_flag
- created_at

Indexes:
- IX_standard_dependency_ref_tenant_source
- IX_standard_dependency_ref_tenant_target

Dependency types:
- PROCESS_TO_PFC
- PFC_TO_SOP
- SOP_TO_STEP
- STEP_TO_MEASURE
- POSITION_TO_STANDARD
- MEASURE_TO_STANDARD

---

# 9. Measures Service Schema

## 9.1 measure
Columns:
- measure_id PK
- tenant_id
- measure_code
- measure_name
- measure_type
- owner_position_id
- unit_of_measure
- formula_expression
- source_type
- frequency_type
- criticality
- status
- created_at
- updated_at

Unique:
- UQ_measure_tenant_code (tenant_id, measure_code)

Indexes:
- IX_measure_tenant_owner_position
- IX_measure_tenant_type
- IX_measure_tenant_status
- IX_measure_tenant_criticality

Measure types:
- KPI
- MP
- MOP
- CP

Source types:
- MANUAL
- SYSTEM
- CALCULATED
- HYBRID

Frequency types:
- REAL_TIME
- HOURLY
- SHIFT
- DAILY
- WEEKLY
- MONTHLY

---

## 9.2 measure_link
Columns:
- measure_link_id PK
- tenant_id
- measure_id FK -> measure.measure_id
- linked_object_type
- linked_object_id
- link_scope_type
- active_flag
- created_at

Indexes:
- IX_measure_link_tenant_measure
- IX_measure_link_tenant_object

Linked object types:
- PROCESS
- PFC_NODE
- SOP
- SOP_STEP

Link scope types:
- PRIMARY
- SECONDARY
- REFERENCE

---

## 9.3 measure_target
Columns:
- measure_target_id PK
- tenant_id
- measure_id FK -> measure.measure_id
- target_type
- target_value
- lower_limit
- upper_limit
- target_scope_json
- effective_from
- effective_to
- active_flag
- created_at
- updated_at

Indexes:
- IX_measure_target_tenant_measure
- IX_measure_target_tenant_effective_dates

Target types:
- STANDARD
- GOAL
- ALERT
- CONTROL_LIMIT

---

## 9.4 measure_source_definition
Columns:
- measure_source_definition_id PK
- tenant_id
- measure_id FK -> measure.measure_id
- source_system
- source_entity
- source_field
- extraction_rule_json
- active_flag
- created_at
- updated_at

Indexes:
- IX_measure_source_definition_tenant_measure
- IX_measure_source_definition_tenant_source_system

---

# 10. Governance Service Schema

## 10.1 approval_request
Columns:
- approval_request_id PK
- tenant_id
- object_type
- object_id
- workflow_policy_code
- status
- submitted_by
- submitted_at
- final_decision_at
- created_at
- updated_at

Indexes:
- IX_approval_request_tenant_object
- IX_approval_request_tenant_status
- IX_approval_request_tenant_submitted_by

Status:
- PENDING_REVIEW
- IN_PROGRESS
- APPROVED
- REJECTED
- CANCELLED

---

## 10.2 approval_step
Columns:
- approval_step_id PK
- tenant_id
- approval_request_id FK -> approval_request.approval_request_id
- step_order
- actor_position_id NULL
- actor_person_id NULL
- step_type
- step_status
- decision
- comments
- acted_at NULL
- created_at

Indexes:
- IX_approval_step_tenant_request
- IX_approval_step_tenant_status
- IX_approval_step_tenant_actor_position
- IX_approval_step_tenant_actor_person

Step types:
- REVIEW
- APPROVAL
- ACKNOWLEDGEMENT

Step status:
- PENDING
- ACTIVE
- COMPLETED
- SKIPPED

Decision:
- APPROVE
- REJECT
- REQUEST_CHANGES

---

## 10.3 revision_request
Columns:
- revision_request_id PK
- tenant_id
- object_type
- object_id
- reason_type
- reason_text
- initiated_by
- initiated_at
- status
- created_at
- updated_at

Indexes:
- IX_revision_request_tenant_object
- IX_revision_request_tenant_status
- IX_revision_request_tenant_initiated_by

Status:
- OPEN
- DRAFT_CREATED
- UNDER_REVIEW
- APPROVED
- REJECTED
- CLOSED

---

## 10.4 impact_analysis
Columns:
- impact_analysis_id PK
- tenant_id
- source_object_type
- source_object_id
- highest_severity
- status
- generated_at
- generated_by
- created_at

Indexes:
- IX_impact_analysis_tenant_source
- IX_impact_analysis_tenant_status

Status:
- GENERATED
- REVIEWED
- CLOSED

---

## 10.5 impact_analysis_item
Columns:
- impact_analysis_item_id PK
- tenant_id
- impact_analysis_id FK -> impact_analysis.impact_analysis_id
- target_object_type
- target_object_id
- severity
- action_required
- blocking_flag
- created_at

Indexes:
- IX_impact_analysis_item_tenant_analysis
- IX_impact_analysis_item_tenant_target
- IX_impact_analysis_item_tenant_severity

Severity:
- INFORMATIONAL
- REVIEW_REQUIRED
- APPROVAL_REQUIRED
- ACTIVATION_BLOCKED

---

# 11. Configuration Service Schema

## 11.1 tenant_configuration
Columns:
- tenant_configuration_id PK
- tenant_id
- module_name
- config_key
- config_value_json
- active_flag
- created_at
- updated_at

Unique:
- UQ_tenant_configuration (tenant_id, module_name, config_key)

Indexes:
- IX_tenant_configuration_tenant_module
- IX_tenant_configuration_tenant_key

---

## 11.2 context_dimension_configuration
Columns:
- context_dimension_configuration_id PK
- tenant_id
- dimension_name
- enabled_flag
- required_flag
- display_order
- validation_rule_json
- active_flag
- created_at
- updated_at

Unique:
- UQ_context_dimension_configuration (tenant_id, dimension_name)

Indexes:
- IX_context_dimension_configuration_tenant_enabled
- IX_context_dimension_configuration_tenant_required

---

# 12. Notification Service Schema

## 12.1 notification_queue
Columns:
- notification_queue_id PK
- tenant_id
- notification_type
- target_person_id NULL
- target_position_id NULL
- channel
- payload_json
- status
- queued_at
- sent_at NULL
- retry_count
- last_error NULL

Indexes:
- IX_notification_queue_tenant_status
- IX_notification_queue_tenant_target_person
- IX_notification_queue_tenant_target_position

Status:
- QUEUED
- SENT
- FAILED
- CANCELLED

Channels:
- EMAIL
- IN_APP
- MOBILE_PUSH
- WEBHOOK

---

# 13. Audit & Traceability Service Schema

## 13.1 audit_event
Columns:
- audit_event_id PK
- tenant_id
- event_id
- event_type
- aggregate_type
- aggregate_id
- actor_id
- correlation_id
- request_id
- payload_json
- occurred_at
- created_at

Indexes:
- IX_audit_event_tenant_aggregate
- IX_audit_event_tenant_event_type
- IX_audit_event_tenant_actor
- IX_audit_event_tenant_correlation

---

## 13.2 object_change_log
Columns:
- object_change_log_id PK
- tenant_id
- object_type
- object_id
- field_name
- old_value_json
- new_value_json
- changed_by
- changed_at
- reason_code NULL

Indexes:
- IX_object_change_log_tenant_object
- IX_object_change_log_tenant_changed_by
- IX_object_change_log_tenant_changed_at

---

## 13.3 processed_event
Used for idempotent event handling.

Columns:
- processed_event_id PK
- tenant_id
- event_id
- consumer_name
- processed_at

Unique:
- UQ_processed_event_tenant_event_consumer (tenant_id, event_id, consumer_name)

Indexes:
- IX_processed_event_tenant_consumer

---

# 14. Recommended Read Model / Projection Tables

These are optional denormalized tables/projections for faster reads.

## 14.1 effective_owner_projection
Columns:
- effective_owner_projection_id PK
- tenant_id
- object_type
- object_id
- owner_position_id
- resolved_person_id
- resolution_status
- context_hash
- refreshed_at

Indexes:
- IX_effective_owner_projection_tenant_object
- IX_effective_owner_projection_tenant_position
- IX_effective_owner_projection_tenant_person

---

## 14.2 standard_lineage_projection
Columns:
- standard_lineage_projection_id PK
- tenant_id
- process_id
- pfc_id
- sop_id
- sop_step_id NULL
- measure_id NULL
- active_flag
- refreshed_at

Indexes:
- IX_standard_lineage_projection_tenant_process
- IX_standard_lineage_projection_tenant_pfc
- IX_standard_lineage_projection_tenant_sop
- IX_standard_lineage_projection_tenant_measure

---

## 14.3 approval_workbench_projection
Columns:
- approval_workbench_projection_id PK
- tenant_id
- approval_request_id
- object_type
- object_id
- pending_with_person_id NULL
- pending_with_position_id NULL
- status
- due_at NULL
- refreshed_at

Indexes:
- IX_approval_workbench_projection_tenant_status
- IX_approval_workbench_projection_tenant_person
- IX_approval_workbench_projection_tenant_position

---

## 14.4 search_index_projection
Columns:
- search_index_projection_id PK
- tenant_id
- object_type
- object_id
- title
- searchable_text
- status
- last_indexed_at

Indexes:
- IX_search_index_projection_tenant_object
- full-text / search-engine-specific index on searchable_text

---

# 15. Referential Integrity Guidance

## 15.1 Hard FK vs Soft FK

Use hard FK inside the same service database.

For references to entities owned by other services:
- prefer soft FK + validation through service APIs/events

Examples:
- `process.owner_position_id` may be a soft FK if Position is stored in another service DB
- if databases are physically isolated by service, enforce through application validation

---

## 15.2 Cascade Rules

Recommended:
- avoid hard cascade deletes for core governed objects
- prefer soft deactivation / lifecycle state change
- preserve historical auditability

---

# 16. Indexing Strategy Guidance

Minimum index patterns:

## High-volume lookup indexes
- tenant + status
- tenant + code
- tenant + owner_position_id
- tenant + effective dates

## Relationship indexes
- tenant + foreign key
- tenant + object type + object id

## Search-oriented indexes
- tenant + title/code/name
- full-text search projection as needed

---

# 17. Archival and Retention Guidance

Recommended:
- keep core governed objects indefinitely or per tenant policy
- archive superseded version snapshots after defined retention threshold if policy permits
- never delete audit_event records without explicit governance policy

Potential archive candidates:
- old notification_queue rows
- stale processed_event rows
- old search projections
- superseded version snapshots beyond retention threshold

---

# 18. Schema Relationship Summary

## Core lineage chain

```text
OrganizationUnit
   ↓
Position
   ↓
RoleSheet
   ↓
Assignment
   ↓
Process
   ↓
PFC
   ↓
SOP
   ↓
SOPStep
   ↓
Measure
Governance chain
Governed Object
   ↓
ApprovalRequest
   ↓
ApprovalStep
   ↓
RevisionRequest
   ↓
ImpactAnalysis
Audit chain
Any Change / Event
   ↓
audit_event
   ↓
object_change_log
________________________________________
19. Relationship to Other Documents
This document should be read with:
•	04_System_Design.md
•	05_Technical_Specification.md
•	07_Data_Contracts.md
•	09_Event_Model.md
•	10_UX_Specification.md
________________________________________
20. Future AI Phase Extensions (Deferred)
Later AI addendum files may introduce additional schema such as:
•	ai_recommendation
•	ai_prompt_context
•	ai_explanation
•	embedding_index
•	knowledge_chunk
•	inference_job
•	model_feedback
These are intentionally excluded from the current core schema.

----- END FILE -----

