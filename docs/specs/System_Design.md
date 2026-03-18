# Daily Work Management (DWM) Platform
## System Design

Version: 1.0
Architecture Style: Microservices
Design Choice: Standardization Service includes PFC + SOP + Versioning

---

# 1. Purpose

This document defines the internal system design of the DWM platform for the core non-AI phase.

It focuses on:

- domain model
- service boundaries
- aggregates and entities
- ownership resolution
- configuration-driven context handling
- change impact logic
- persistence boundaries
- inter-service interaction patterns

This document is intended for:

- solution architects
- backend engineers
- integration engineers
- QA leads
- AI-assisted coding workflows

---

# 2. System Design Principles

## 2.1 Domain Ownership

Each service owns its domain data and logic.

Examples:

- Organization Service owns organization hierarchy
- Role & Assignment Service owns positions, role sheets, and assignments
- Process Registry Service owns process registry
- Standardization Service owns PFC, SOP, and standard versions
- Measures Service owns KPIs, MPs, MOPs, and CPs
- Governance Service owns approvals and policy workflows

---

## 2.2 Position-Centric Ownership

Business ownership is tied to positions, not individuals.

Resolution model:

Process / SOP / Measure Owner
→ Position
→ Active Assignment
→ Effective Person

This prevents ownership loss when people change.

---

## 2.3 Configuration-Driven Context

Context dimensions are configurable.

Supported dimensions may include:

- enterprise
- site
- plant
- department
- line
- work cell
- shift
- area
- product family
- machine

Each tenant may enable only the dimensions they need.

---

## 2.4 Controlled Standard Lifecycle

All standards must follow a governed lifecycle:

Draft
→ Review
→ Approved
→ Effective
→ Superseded / Retired

---

## 2.5 Event-Based Integration

Cross-service dependencies should rely primarily on events and read APIs, not direct shared database access.

---

# 3. High-Level Service Model

## 3.1 Core Services

### Identity & Access Service
Responsibilities:
- authentication
- authorization
- user identity federation
- token issuance

### Organization Service
Responsibilities:
- org unit hierarchy
- site / plant / department structures
- org heads
- context hierarchy references

### Role & Assignment Service
Responsibilities:
- position catalog
- multi-level role sheets
- person master
- person-position assignments
- person overlays
- delegation / acting roles
- ownership resolution support

### Process Registry Service
Responsibilities:
- process master
- subprocess hierarchy
- process ownership references
- participant mapping
- process criticality
- process applicability scope

### Standardization Service
Responsibilities:
- PFC creation and management
- PFC nodes and connectors
- SOP authoring
- SOP step modeling
- standard attachments
- version snapshots
- standard lifecycle state
- standard impact references

### Measures Service
Responsibilities:
- KPI / MP / MOP / CP definitions
- measure linkage to process / PFC / SOP / step
- threshold definitions
- target definitions
- owner position mapping
- frequency / source configuration

### Governance Service
Responsibilities:
- review / approval workflows
- policy rules
- validation orchestration
- revision requests
- approval audit trail

### Notification Service
Responsibilities:
- approval alerts
- ownership gap alerts
- revision notifications
- dependency review notifications

### Audit & Traceability Service
Responsibilities:
- event audit trail
- object change audit
- approval decisions
- historical lineage records

### Configuration Service
Responsibilities:
- enabled context dimensions
- client-specific feature toggles
- workflow rule templates
- validation policy switches

---

# 4. Bounded Contexts

## 4.1 Organization Context
Owned by Organization Service.

Core entities:
- OrganizationUnit
- Site
- Plant
- Department
- Team

---

## 4.2 Role & Accountability Context
Owned by Role & Assignment Service.

Core entities:
- Position
- RoleSheet
- Person
- Assignment
- AssignmentContext
- ResponsibilityOverlay
- Delegation

---

## 4.3 Process Context
Owned by Process Registry Service.

Core entities:
- Process
- SubProcess
- ProcessParticipant
- ProcessApplicability
- ProcessOwnershipReference

---

## 4.4 Standardization Context
Owned by Standardization Service.

Core entities:
- PFC
- PFCNode
- PFCConnector
- SOP
- SOPStep
- StandardAttachment
- StandardVersion
- StandardDependencyReference

---

## 4.5 Measurement Context
Owned by Measures Service.

Core entities:
- Measure
- MeasureType
- MeasureTarget
- MeasureThreshold
- MeasureLink
- MeasureSourceDefinition

---

## 4.6 Governance Context
Owned by Governance Service.

Core entities:
- ApprovalRequest
- ApprovalStep
- ApprovalDecision
- RevisionRequest
- ValidationPolicy
- WorkflowPolicy

---

# 5. Aggregate Design

## 5.1 Organization Aggregate
Root:
- OrganizationUnit

Children:
- Organization relationships
- org metadata
- context hierarchy bindings

Constraints:
- hierarchy integrity
- no circular parent-child relationships

---

## 5.2 Position Aggregate
Root:
- Position

Children:
- position metadata
- reporting relationships
- authority capabilities

Constraints:
- valid reporting chain
- unique active position code per tenant/context policy

---

## 5.3 Role Sheet Aggregate
Root:
- RoleSheet

Children:
- role responsibilities
- owned process references
- owned measure references
- standard responsibilities
- authority matrix
- competency references

Constraints:
- one effective active role sheet version per level and scope
- inheritance chain integrity

---

## 5.4 Assignment Aggregate
Root:
- Assignment

Children:
- assignment contexts
- primary/secondary designation
- effective dates
- overlay references
- delegation references

Constraints:
- no invalid overlap by policy
- context compatibility with tenant configuration
- one primary assignment per person-position-context policy

---

## 5.5 Process Aggregate
Root:
- Process

Children:
- participant mappings
- applicability scope
- ownership reference
- criticality attributes

Constraints:
- active process must have owner position
- participant references must be valid positions or org roles

---

## 5.6 PFC Aggregate
Root:
- PFC

Children:
- PFCNode
- PFCConnector
- node responsibility references
- critical node flags

Constraints:
- exactly one Start node
- at least one End node
- connectors must reference valid nodes
- active PFC must belong to active Process
- version integrity must be preserved

---

## 5.7 SOP Aggregate
Root:
- SOP

Children:
- SOPStep
- step references
- attachments
- safety notes
- quality notes
- input/output definitions
- measure links
- checkpoint links

Constraints:
- active SOP must have owner position
- step sequence must be contiguous by policy
- required linked PFC nodes must be valid
- effective dates must not overlap invalidly

---

## 5.8 Measure Aggregate
Root:
- Measure

Children:
- targets
- thresholds
- source definitions
- business object links
- ownership references

Constraints:
- active measure must have type
- active measure must have owner position
- thresholds must be valid for configured type
- source definition required by policy

---

## 5.9 Approval Aggregate
Root:
- ApprovalRequest

Children:
- approval steps
- reviewer assignments
- decisions
- comments
- workflow snapshots

Constraints:
- cannot activate object without completed workflow
- reject / rework path must preserve traceability

---

# 6. Key Domain Entities

## 6.1 OrganizationUnit
Attributes:
- org_unit_id
- tenant_id
- org_unit_code
- org_unit_name
- org_unit_type
- parent_org_unit_id
- site_id
- active_flag
- effective_from
- effective_to

---

## 6.2 Position
Attributes:
- position_id
- tenant_id
- position_code
- position_name
- position_scope_type
- org_unit_id
- reports_to_position_id
- position_level
- can_own_process_flag
- can_review_flag
- can_approve_flag
- can_audit_flag
- active_flag

Position scope type supports:
- global template
- local contextual position

---

## 6.3 RoleSheet
Attributes:
- role_sheet_id
- tenant_id
- role_sheet_level
- parent_role_sheet_id
- linked_position_id
- linked_org_unit_id
- purpose
- responsibilities_json
- authority_matrix_json
- competency_requirements_json
- version_no
- status
- effective_from
- effective_to

Role sheet levels:
- enterprise
- site
- department
- position

---

## 6.4 Person
Attributes:
- person_id
- tenant_id
- employee_code
- full_name
- email
- employment_type
- home_org_unit_id
- status
- joined_on
- separated_on

---

## 6.5 Assignment
Attributes:
- assignment_id
- tenant_id
- person_id
- position_id
- assignment_type
- primary_flag
- effective_from
- effective_to
- status

Assignment types:
- permanent
- temporary
- acting
- delegated

---

## 6.6 AssignmentContext
Attributes:
- assignment_context_id
- assignment_id
- context_dimension
- context_value_id
- active_flag

Examples:
- site = Chennai
- line = Assembly Line 1
- shift = Night

---

## 6.7 ResponsibilityOverlay
Attributes:
- overlay_id
- assignment_id
- object_type
- object_id
- override_type
- old_value_json
- new_value_json
- reason_code
- effective_from
- effective_to
- status

---

## 6.8 Process
Attributes:
- process_id
- tenant_id
- process_code
- process_name
- description
- owner_position_id
- criticality
- status
- applicable_scope_json
- process_category

---

## 6.9 ProcessParticipant
Attributes:
- participant_id
- process_id
- participant_position_id
- participant_role_type

Participant role types:
- participant
- reviewer
- approver
- backup_owner
- auditor

---

## 6.10 PFC
Attributes:
- pfc_id
- tenant_id
- process_id
- pfc_name
- version_no
- status
- owner_position_id
- diagram_version_hash
- effective_from
- effective_to

---

## 6.11 PFCNode
Attributes:
- pfc_node_id
- pfc_id
- node_type
- node_code
- node_name
- responsible_position_id
- critical_flag
- exception_flag
- rework_flag
- metadata_json

Node types:
- Start
- End
- Activity
- Decision
- Handoff
- Inspection
- Rework
- Escalation
- Exception
- ExternalInterface

---

## 6.12 PFCConnector
Attributes:
- pfc_connector_id
- pfc_id
- from_node_id
- to_node_id
- condition_expression
- connector_type

---

## 6.13 SOP
Attributes:
- sop_id
- tenant_id
- process_id
- pfc_id
- sop_code
- sop_title
- owner_position_id
- reviewer_position_id
- approver_position_id
- version_no
- status
- effective_from
- effective_to
- change_summary

---

## 6.14 SOPStep
Attributes:
- sop_step_id
- sop_id
- pfc_node_id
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

---

## 6.15 StandardAttachment
Attributes:
- attachment_id
- object_type
- object_id
- file_name
- mime_type
- storage_reference
- version_no
- active_flag

---

## 6.16 StandardVersion
Attributes:
- standard_version_id
- object_type
- object_id
- version_no
- snapshot_json
- status
- revision_reason
- created_by
- created_at
- approved_by
- approved_at

---

## 6.17 Measure
Attributes:
- measure_id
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

Measure types:
- KPI
- MP
- MOP
- CP

Source types:
- manual
- system
- calculated
- hybrid

---

## 6.18 MeasureLink
Attributes:
- measure_link_id
- measure_id
- linked_object_type
- linked_object_id
- link_scope_type

Linked object types:
- process
- pfc_node
- sop
- sop_step

---

## 6.19 MeasureTarget
Attributes:
- measure_target_id
- measure_id
- target_type
- target_value
- lower_limit
- upper_limit
- target_scope_json
- effective_from
- effective_to

---

## 6.20 ApprovalRequest
Attributes:
- approval_request_id
- object_type
- object_id
- workflow_policy_id
- status
- submitted_by
- submitted_at
- final_decision_at

---

## 6.21 ApprovalStep
Attributes:
- approval_step_id
- approval_request_id
- step_order
- reviewer_position_id
- approver_position_id
- step_status
- comments

---

## 6.22 RevisionRequest
Attributes:
- revision_request_id
- object_type
- object_id
- reason_type
- reason_text
- initiated_by
- initiated_at
- status

---

# 7. Standardization Service Internal Design

Option A is adopted:
PFC + SOP + Versioning belong to one Standardization Service.

## 7.1 Why this design is chosen

Advantages:
- fewer distributed transactions
- easier lifecycle coordination
- simpler revision handling
- simpler dependency tracking
- reduced API chatter between PFC and SOP domains

Trade-off:
- larger service boundary
- but better coherence for current product stage

---

## 7.2 Internal Modules in Standardization Service

### PFC Module
Responsibilities:
- maintain PFC definitions
- maintain nodes and connectors
- maintain PFC versions

### SOP Module
Responsibilities:
- maintain SOP headers
- maintain SOP steps
- maintain standard attachments

### Versioning Module
Responsibilities:
- snapshot active versions
- create draft revisions
- supersede prior versions
- expose change comparison data

### Dependency Module
Responsibilities:
- record references from SOP to PFC nodes
- record impacted downstream dependencies
- expose impact analysis metadata

---

# 8. Ownership Resolution Engine

## 8.1 Purpose

Resolve the actual responsible person from position-based ownership and context-aware assignments.

---

## 8.2 Inputs

- owner_position_id
- tenant_id
- context map
- effective date

Example context map:
- site = Chennai
- line = L1
- shift = Day

---

## 8.3 Resolution Logic

Step 1:
Find active assignments for owner_position_id.

Step 2:
Filter assignments by effective date.

Step 3:
Filter assignments by enabled context dimensions.

Step 4:
If one assignment matches, resolve to that person.

Step 5:
If multiple assignments match:
- choose primary assignment
- else raise conflict

Step 6:
If none match:
- raise ownership gap event
- return unresolved state

---

## 8.4 Outputs

- resolved_person_id
- resolution_status
- resolution_reason

Possible statuses:
- resolved
- ownership_gap
- ambiguous_assignment
- invalid_context

---

# 9. Role Sheet Composition Engine

## 9.1 Purpose

Create effective role responsibilities by composing role sheets at multiple levels.

Hierarchy:
- enterprise
- site
- department
- position
- person overlay

---

## 9.2 Inputs

- position_id
- context map
- person_id (optional)
- evaluation date

---

## 9.3 Composition Rules

Base responsibilities are loaded from enterprise role sheet.

Then apply:
- site adjustments
- department adjustments
- position role sheet
- person overlay

Conflict policy:
- lower level overrides higher level
- person overlay overrides all
- policy validation may restrict prohibited overrides

---

## 9.4 Outputs

- effective_responsibility_profile
- effective_authority_matrix
- effective_process_refs
- effective_measure_refs

---

# 10. Change Impact Engine

## 10.1 Purpose

Determine downstream impact when a standard or dependency changes.

---

## 10.2 Triggering Objects

Impact analysis is triggered by changes to:
- Position
- RoleSheet
- Assignment
- Process
- PFC
- SOP
- SOPStep
- Measure

---

## 10.3 Dependency Graph

Examples:
- Process → PFC
- PFC → SOP
- SOP → SOPStep
- SOPStep → Measure
- RoleSheet → Process ownership
- Assignment → effective person resolution

---

## 10.4 Impact Rules

### If Position changes
Review:
- role sheets
- process ownership
- measure ownership
- approval routing

### If RoleSheet changes
Review:
- person overlays
- process mappings
- measure mappings
- approvals

### If Process changes
Review:
- PFC
- SOP
- measures
- participants

### If PFC changes
Review:
- SOP mappings
- step mappings
- measure links
- runtime definitions

### If SOP changes
Review:
- active runtime definitions
- measure links
- training impact
- approval trail

### If Measure changes
Review:
- thresholds
- runtime monitoring
- abnormality logic
- dependent reports

---

## 10.5 Outputs

- impacted_object_list
- impact_severity
- required_followup_actions
- approval_blocking_flags

Impact severities:
- informational
- review_required
- approval_required
- activation_blocked

---

# 11. Validation Engine

## 11.1 Purpose

Enforce business rules before objects move to next lifecycle state.

---

## 11.2 Validation Types

### Structural Validation
Examples:
- PFC must have Start and End
- SOP must have at least one step
- active process must have owner position

### Referential Validation
Examples:
- linked PFC node must exist
- responsible position must exist
- measure links must reference valid objects

### Policy Validation
Examples:
- approval required before activation
- context fields required if enabled
- certain critical objects require reviewer and approver

### Integrity Validation
Examples:
- no overlapping effective versions by policy
- no orphaned downstream object after supersession

---

## 11.3 Validation Outcomes

- pass
- warning
- blocking_error

Warnings may allow save but not activation.
Blocking errors prevent workflow transition.

---

# 12. Configuration Engine Design

## 12.1 Purpose

Enable tenant-specific flexibility without code changes.

---

## 12.2 Configuration Categories

### Context Configuration
Examples:
- enable_site
- enable_line
- enable_shift
- enable_product_family

### Governance Configuration
Examples:
- require_reviewer_for_sop
- require_measure_for_active_sop
- require_backup_owner_for_critical_process

### Role Model Configuration
Examples:
- enable_person_overlay
- enable_delegation
- enable_multi_level_role_sheets

### Validation Configuration
Examples:
- allow_multiple_active_assignments
- require_primary_assignment
- block_activation_on_ownership_gap

---

## 12.3 Storage Pattern

Configurations are stored per tenant and optionally per module.

Resolution order:
- platform default
- tenant override
- module override
- context-specific override

---

# 13. Data Access Pattern

## 13.1 Service-Owned Databases

Each service owns its write model database.

No service writes directly to another service’s database.

---

## 13.2 Read Patterns

Allowed read patterns:
- synchronous query API for current-state reads
- event-driven projections for reporting and cached lookups

Examples:
- Standardization Service may query Process Registry Service for process validity
- Governance Service may query Standardization Service for object status
- Notification Service consumes approval events asynchronously

---

## 13.3 Recommended Projection Models

Projection / read models may be created for:
- effective ownership view
- standard dependency graph
- approval dashboard
- tenant context dictionary
- object lineage audit view

---

# 14. Transaction Strategy

## 14.1 Local Transactions

Each service uses local ACID transactions for its own data.

---

## 14.2 Cross-Service Consistency

Cross-service consistency is eventual where possible.

Patterns:
- event publication after successful commit
- compensating actions for failed downstream workflows
- retry and dead-letter queue for event handling failures

---

## 14.3 Workflow Coordination

Governance Service acts as orchestration point for:
- approvals
- revision workflows
- activation gating

It does not own object data, only workflow state and policies.

---

# 15. Error Handling Design

## 15.1 Ownership Gap
Condition:
No valid person assignment for owner position.

Handling:
- emit OwnershipGapDetected event
- return unresolved status
- optionally block activation by policy

---

## 15.2 Ambiguous Resolution
Condition:
Multiple active matching assignments without valid tie-break rule.

Handling:
- return ambiguity error
- notify admin
- do not auto-select unless allowed by policy

---

## 15.3 Invalid Dependency
Condition:
Linked object is missing, superseded, or incompatible.

Handling:
- block activation
- record dependency validation error

---

## 15.4 Version Conflict
Condition:
Concurrent revision or overlapping effective version.

Handling:
- optimistic concurrency error
- require user refresh and rebase

---

# 16. Auditability Design

All critical actions must be auditable.

Audit records should capture:
- who created / changed / approved
- what object changed
- previous and new values
- when change occurred
- why change occurred, if reason required

Audit sources:
- domain events
- workflow decisions
- version snapshots
- configuration changes

---

# 17. Suggested Read Models

## 17.1 Effective Responsibility View
Used by UI and notifications.

Contains:
- object id
- owner position
- resolved person
- context scope
- resolution status

---

## 17.2 Standard Lineage View
Shows:
- process
- PFC
- SOP
- SOP steps
- measures
- active versions

---

## 17.3 Approval Workbench View
Shows:
- pending approvals
- blockers
- dependent impacts
- overdue reviews

---

## 17.4 Assignment Coverage View
Shows:
- positions without active assignment
- ambiguous assignments
- expired assignments impacting ownership

---

# 18. Relationship to Other Documents

This document should be read with:
- 01_Functional_Specification.md
- 02_Architecture_Overview.md
- 03_Process_Flows.md
- 05_Technical_Specification.md
- 07_Data_Contracts.md
- 08_Data_Schema.md
- 09_Event_Model.md
- 10_UX_Specification.md

---

# 19. Future Phase-2 AI Considerations

This design intentionally reserves extension points for later AI modules.

Likely future AI interaction points:
- standard drafting assistance in Standardization Service
- impact suggestion assistance in Change Impact Engine
- ownership anomaly recommendations in Assignment domain
- measure suggestion and threshold assistance in Measures domain

These features are deferred and documented separately in AI addendum files.