# Daily Work Management (DWM) Platform
## Technical Specification

Version: 1.0
Architecture Style: Microservices
Scope: Core Platform – Standardization First

---

# 1. Purpose

This document defines the technical implementation guidance for the DWM platform.

It covers:

- service APIs
- command and query responsibilities
- validation rules
- orchestration patterns
- concurrency handling
- persistence patterns
- integration contracts at service level
- non-functional technical controls

This document is intended for:

- backend engineers
- technical architects
- integration developers
- QA automation engineers
- AI-assisted coding workflows

---

# 2. Technical Architecture Baseline

## 2.1 Service Communication Model

The platform uses a hybrid communication model:

### Synchronous
Used for:
- command submission
- current state validation
- immediate UI reads requiring latest data

Mechanism:
- REST APIs over HTTPS

### Asynchronous
Used for:
- lifecycle notifications
- downstream updates
- audit propagation
- read model refresh
- dependency notifications

Mechanism:
- event bus / message broker

---

## 2.2 API Design Style

API style:
- resource-oriented REST
- JSON request/response payloads
- versioned URI strategy

Recommended pattern:

```text
/api/v1/{service-domain}/{resource}
Examples:
•	/api/v1/processes
•	/api/v1/standardization/pfcs
•	/api/v1/standardization/sops
•	/api/v1/measures
•	/api/v1/governance/approvals
________________________________________
2.3 Tenant Handling
Every request must be tenant-scoped.
Tenant propagation options:
•	tenant header
•	JWT tenant claim
•	API gateway injected tenant context
Recommended runtime rule:
•	gateway validates tenant context
•	downstream services trust propagated tenant id
•	services never infer tenant implicitly
________________________________________
3. Cross-Cutting Technical Standards
3.1 API Response Envelope
Recommended standard envelope:
{
  "success": true,
  "data": {},
  "errors": [],
  "meta": {
    "requestId": "REQ-123",
    "timestamp": "2026-03-12T10:00:00Z"
  }
}
For list APIs:
{
  "success": true,
  "data": {
    "items": [],
    "page": 1,
    "pageSize": 20,
    "total": 120
  },
  "errors": [],
  "meta": {}
}
________________________________________
3.2 Error Contract
Recommended error structure:
{
  "success": false,
  "data": null,
  "errors": [
    {
      "code": "OWNERSHIP_GAP",
      "message": "No active assignment found for owner position",
      "field": "ownerPositionId",
      "severity": "ERROR"
    }
  ],
  "meta": {
    "requestId": "REQ-123"
  }
}
Error severity values:
•	INFO
•	WARNING
•	ERROR
•	BLOCKING
________________________________________
3.3 Idempotency
Required for:
•	create operations invoked by external integration
•	approval actions
•	revision creation
•	event consumers
Recommended:
•	Idempotency-Key header for external POST APIs
•	internal deduplication key for event consumers
________________________________________
3.4 Correlation and Traceability
Every request and event should carry:
•	request_id
•	correlation_id
•	tenant_id
•	actor_id
•	timestamp
These identifiers must flow across services.
________________________________________
4. Service API Specifications
4.1 Organization Service
Commands
Create Organization Unit
POST /api/v1/organization/units
Purpose:
Create enterprise/site/department/team node.
Validations:
•	parent org unit must exist if provided
•	org unit type must be allowed under parent type
•	code uniqueness must hold within tenant policy
________________________________________
Update Organization Unit
PUT /api/v1/organization/units/{orgUnitId}
Purpose:
Update org unit metadata.
Validations:
•	active child units must remain structurally valid
•	circular hierarchy must not be introduced
________________________________________
Activate / Deactivate Organization Unit
POST /api/v1/organization/units/{orgUnitId}/activate
POST /api/v1/organization/units/{orgUnitId}/deactivate
Validations:
•	deactivation impact should be checked on linked positions and assignments
________________________________________
Queries
Get Organization Tree
GET /api/v1/organization/tree
Get Organization Unit
GET /api/v1/organization/units/{orgUnitId}
Search Organization Units
GET /api/v1/organization/units?type=&status=&parentId=
________________________________________
4.2 Role & Assignment Service
Commands
Create Position
POST /api/v1/roles/positions
Validations:
•	position code unique by tenant and scope policy
•	org unit must exist if local position
•	reporting position must be valid if provided
________________________________________
Create Role Sheet
POST /api/v1/roles/role-sheets
Validations:
•	role sheet level must be valid
•	linked position required for position-level role sheet
•	parent role sheet must be compatible for inheritance
________________________________________
Submit Role Sheet for Approval
POST /api/v1/roles/role-sheets/{roleSheetId}/submit
Validations:
•	required fields complete
•	no blocking policy violations
•	valid workflow policy exists
________________________________________
Create Person
POST /api/v1/assignments/persons
Validations:
•	employee code uniqueness by tenant
•	email uniqueness by policy
•	employment type valid
________________________________________
Create Assignment
POST /api/v1/assignments
Validations:
•	person exists
•	position exists
•	effective dates valid
•	required enabled contexts provided
•	assignment overlap checked per tenant policy
________________________________________
Create Responsibility Overlay
POST /api/v1/assignments/{assignmentId}/overlays
Validations:
•	assignment active or future-dated
•	override type allowed by configuration
•	prohibited authority overrides blocked
________________________________________
Create Delegation
POST /api/v1/assignments/delegations
Validations:
•	delegate person active
•	delegated scope allowed
•	effective dates valid
•	no conflicting active delegation by policy
________________________________________
Queries
Get Position
GET /api/v1/roles/positions/{positionId}
Search Positions
GET /api/v1/roles/positions?orgUnitId=&scopeType=&active=
Get Effective Role Profile
GET /api/v1/roles/effective-profile?positionId=&personId=&context=
Get Assignments by Position
GET /api/v1/assignments?positionId=&active=
Resolve Effective Owner
GET /api/v1/assignments/resolve-owner?positionId=&context=
________________________________________
4.3 Process Registry Service
Commands
Create Process
POST /api/v1/processes
Validations:
•	process code unique by tenant
•	owner position exists
•	required context scope valid
•	criticality valid enum
________________________________________
Update Process
PUT /api/v1/processes/{processId}
Validations:
•	active linked standards checked for impact
•	owner position changes trigger ownership review
________________________________________
Add Process Participant
POST /api/v1/processes/{processId}/participants
Validations:
•	participant position exists
•	participant role type valid
•	no invalid duplicate role mapping by policy
________________________________________
Activate Process
POST /api/v1/processes/{processId}/activate
Validations:
•	process has owner position
•	structural data complete
•	governance policy passes
________________________________________
Queries
Get Process
GET /api/v1/processes/{processId}
Search Processes
GET /api/v1/processes?category=&ownerPositionId=&status=
Get Process Dependency Summary
GET /api/v1/processes/{processId}/dependencies
________________________________________
4.4 Standardization Service
Standardization Service includes:
•	PFC
•	SOP
•	attachments
•	versioning metadata
•	dependency references
Commands
Create PFC
POST /api/v1/standardization/pfcs
Validations:
•	process exists
•	owner position exists
•	versioning policy valid
________________________________________
Add PFC Node
POST /api/v1/standardization/pfcs/{pfcId}/nodes
Validations:
•	node type valid
•	responsible position valid if required
•	no duplicate node code by policy
________________________________________
Add PFC Connector
POST /api/v1/standardization/pfcs/{pfcId}/connectors
Validations:
•	from/to nodes exist
•	no invalid circular connection by policy
•	decision connector conditions valid if required
________________________________________
Submit PFC for Approval
POST /api/v1/standardization/pfcs/{pfcId}/submit
Validations:
•	exactly one Start node
•	at least one End node
•	all connectors valid
•	mandatory node responsibilities complete
•	process still active
________________________________________
Create SOP
POST /api/v1/standardization/sops
Validations:
•	linked process exists
•	linked PFC exists if required
•	owner/reviewer/approver positions valid
________________________________________
Add SOP Step
POST /api/v1/standardization/sops/{sopId}/steps
Validations:
•	sequence number valid
•	linked PFC node valid if provided
•	responsible position valid
•	required input/output/evidence fields enforced by policy
________________________________________
Upload Attachment
POST /api/v1/standardization/attachments
Validations:
•	linked object exists
•	file type allowed
•	size within policy limits
________________________________________
Submit SOP for Approval
POST /api/v1/standardization/sops/{sopId}/submit
Validations:
•	mandatory metadata complete
•	at least one step exists
•	required linked measures/checkpoints enforced by policy
•	reviewer and approver defined if required
________________________________________
Create Revision
POST /api/v1/standardization/revisions
Validations:
•	target object exists and is revisionable
•	no conflicting draft revision by policy
•	valid reason type supplied
System action:
•	clone active version into draft snapshot
________________________________________
Activate Approved Standard
POST /api/v1/standardization/{objectType}/{objectId}/activate
Validations:
•	approval completed
•	no blocking dependency issues
•	no overlapping effective version conflict
________________________________________
Queries
Get PFC
GET /api/v1/standardization/pfcs/{pfcId}
Get SOP
GET /api/v1/standardization/sops/{sopId}
Get Active Standard Version
GET /api/v1/standardization/{objectType}/{objectId}/active-version
Compare Versions
GET /api/v1/standardization/{objectType}/{objectId}/versions/compare?from=&to=
Get Dependency Map
GET /api/v1/standardization/{objectType}/{objectId}/dependencies
________________________________________
4.5 Measures Service
Commands
Create Measure
POST /api/v1/measures
Validations:
•	measure code unique by tenant
•	measure type valid
•	owner position exists
•	source type valid
________________________________________
Link Measure
POST /api/v1/measures/{measureId}/links
Validations:
•	linked object exists
•	linked object type supported
•	duplicate link policy honored
________________________________________
Define Target
POST /api/v1/measures/{measureId}/targets
Validations:
•	target values valid for unit/type
•	limits logically consistent
•	scope context valid
________________________________________
Publish Measure
POST /api/v1/measures/{measureId}/publish
Validations:
•	required attributes complete
•	owner position exists
•	at least one valid link if required by policy
________________________________________
Queries
Get Measure
GET /api/v1/measures/{measureId}
Search Measures
GET /api/v1/measures?type=&status=&ownerPositionId=
Get Measure Links
GET /api/v1/measures/{measureId}/links
________________________________________
4.6 Governance Service
Commands
Submit Object for Approval
POST /api/v1/governance/approvals
Purpose:
Create approval request for supported object type.
Validations:
•	object exists
•	object in submittable state
•	workflow policy resolved successfully
________________________________________
Record Review Decision
POST /api/v1/governance/approvals/{approvalRequestId}/review
Validations:
•	actor authorized
•	step active
•	decision enum valid
Decision values:
•	APPROVE
•	REJECT
•	REQUEST_CHANGES
________________________________________
Initiate Revision Request
POST /api/v1/governance/revisions
Validations:
•	revision policy exists
•	object revisionable
•	reason required by policy
________________________________________
Run Impact Analysis
POST /api/v1/governance/impact-analysis
Validations:
•	object exists
•	supported object type
•	dependency graph available
________________________________________
Queries
Get Approval Request
GET /api/v1/governance/approvals/{approvalRequestId}
List Pending Approvals
GET /api/v1/governance/approvals/pending?actorId=&roleId=
Get Impact Report
GET /api/v1/governance/impact-analysis/{impactId}
________________________________________
4.7 Configuration Service
Commands
Set Tenant Configuration
POST /api/v1/configuration/tenants/{tenantId}
Update Module Configuration
PUT /api/v1/configuration/tenants/{tenantId}/modules/{moduleName}
Validations:
•	config keys supported
•	value types valid
•	config dependency rules pass
________________________________________
Queries
Get Effective Configuration
GET /api/v1/configuration/effective?tenantId=&moduleName=
Get Enabled Context Dimensions
GET /api/v1/configuration/contexts?tenantId=
________________________________________
5. Command / Query Responsibility Split
5.1 Commands
Commands modify state.
Examples:
•	create process
•	add PFC node
•	submit SOP for approval
•	create measure
•	activate assignment
Technical rules:
•	commands should be validated before state change
•	command handlers should be idempotent where needed
•	command responses should include resulting object id and current status
________________________________________
5.2 Queries
Queries do not modify state.
Examples:
•	get process
•	search SOPs
•	resolve effective owner
•	get impact report
Technical rules:
•	queries may use optimized read models
•	queries may combine data from projections
•	queries should not trigger state transitions
________________________________________
6. Validation Rules by Domain
6.1 Organization Rules
•	parent org unit must exist
•	invalid hierarchy type combinations blocked
•	circular references blocked
•	inactive parent may block active child by policy
________________________________________
6.2 Position / Role Rules
•	active position must belong to valid scope
•	role sheet inheritance chain must be valid
•	role sheet effective version overlap blocked by policy
•	authority matrix must honor segregation-of-duties rules
________________________________________
6.3 Assignment Rules
•	person and position must exist
•	required context dimensions must be populated if enabled
•	overlapping assignments handled by tenant policy
•	at least one primary assignment required where policy demands
•	delegation cannot outlive source authorization
________________________________________
6.4 Process Rules
•	active process must have owner position
•	critical process may require backup owner
•	process applicability context must use enabled dimensions only
•	participant roles must be valid
________________________________________
6.5 PFC Rules
•	Start node count must equal one
•	End node count must be one or more
•	connectors must reference valid nodes
•	orphan nodes disallowed on activation
•	critical nodes may require responsible position and control metadata
________________________________________
6.6 SOP Rules
•	SOP must have owner position
•	SOP must have at least one step
•	step sequence must be unique within SOP
•	required linked PFC node enforced by tenant policy
•	evidence requirement mandatory for configured critical steps
•	reviewer/approver required by policy
________________________________________
6.7 Measure Rules
•	active measure must have owner position
•	target ranges must be logically valid
•	linked object must support measure type
•	CP and MOP may require step-level link by policy
________________________________________
6.8 Governance Rules
•	only submittable objects may enter approval workflow
•	rejected workflow returns object to editable state
•	activation blocked unless approval completed
•	impact severity "activation_blocked" must block publish/activate
________________________________________
7. Orchestration Patterns
7.1 Approval Orchestration
Primary orchestrator:
•	Governance Service
Flow:
1.	object service marks object as submitted
2.	Governance Service resolves workflow
3.	reviewers act on steps
4.	Governance Service publishes approval outcome
5.	object service updates lifecycle state
________________________________________
7.2 Revision Orchestration
Primary orchestrator:
•	Governance Service
Flow:
1.	user initiates revision
2.	Governance Service validates policy
3.	object service clones active version to draft
4.	impact analysis executed
5.	approval flow initiated
6.	approved version activated
7.	prior version superseded
________________________________________
7.3 Ownership Resolution Orchestration
Primary resolver:
•	Role & Assignment Service
Flow:
1.	requesting service sends owner position + context
2.	Assignment Service loads active assignments
3.	Configuration Service provides enabled context rules
4.	Assignment Service resolves person or returns gap/conflict
________________________________________
8. Concurrency and Consistency
8.1 Optimistic Concurrency
Required for:
•	SOP editing
•	PFC editing
•	revision updates
•	configuration updates
•	approval decisions
Recommended fields:
•	version_no
•	row_version
•	updated_at
API pattern:
•	require If-Match or object version in update requests
________________________________________
8.2 Eventual Consistency
Used for:
•	read model refresh
•	dependency graph projections
•	notification triggers
•	audit aggregation
Implication:
UI should distinguish:
•	current write model status
•	projected dashboard status
________________________________________
8.3 Duplicate Event Handling
Consumers must deduplicate by:
•	event_id
•	aggregate_id + version_no
•	idempotency key
________________________________________
9. Persistence and Data Access
9.1 Write Model Storage
Each service stores its own normalized write model.
________________________________________
9.2 Read Model Storage
Optional read models may be denormalized for:
•	search
•	dashboards
•	dependency view
•	approval inbox
•	effective ownership view
________________________________________
9.3 Search Strategy
Recommended:
•	relational DB for write model
•	search index / read projection for keyword and filtered retrieval
Search use cases:
•	SOP search
•	process search
•	measure search
•	role sheet search
________________________________________
10. File and Attachment Handling
10.1 Storage Strategy
Attachments should use object storage.
Metadata stored in service DB:
•	attachment id
•	storage key
•	mime type
•	linked object
Recommended object storage:
•	S3 / Azure Blob / equivalent
________________________________________
10.2 Security Rules
•	virus scan if enterprise policy requires
•	signed URL or proxy download
•	tenant isolation required
•	allowed file types configurable
________________________________________
11. Security Technical Controls
11.1 Authentication
•	OAuth2 / OIDC
•	SSO integration supported
11.2 Authorization
•	RBAC required
•	object-level permissions may be enforced by domain service
•	reviewer / approver permissions validated per workflow step
11.3 Audit
Audit logs required for:
•	create/update/delete where applicable
•	approvals
•	revisions
•	config changes
•	delegation creation
________________________________________
12. Observability Technical Controls
12.1 Logging
Structured logs must include:
•	timestamp
•	tenant_id
•	request_id
•	correlation_id
•	actor_id
•	service_name
•	log_level
•	message
•	exception details if any
________________________________________
12.2 Metrics
Recommended service metrics:
•	request count
•	request latency
•	error rate
•	approval cycle time
•	ownership resolution failures
•	revision creation count
•	event consumer lag
________________________________________
12.3 Tracing
Distributed tracing required across:
•	API gateway
•	command flows
•	approval orchestration
•	ownership resolution
•	revision orchestration
________________________________________
13. Performance and Scalability Controls
13.1 Performance Targets
Recommended baseline:
•	API p95 < 500 ms for simple reads
•	API p95 < 1.5 sec for standard writes
•	approval inbox queries < 2 sec
•	ownership resolution < 300 ms under normal load
________________________________________
13.2 Scalability
•	stateless service instances
•	horizontal scale
•	async background workers for heavy flows
•	cache config and reference data
•	isolate read-heavy projections from write path
________________________________________
14. Testing Requirements
14.1 Unit Testing
Required for:
•	validators
•	ownership resolution logic
•	role composition logic
•	impact analysis rules
•	lifecycle transitions
________________________________________
14.2 Integration Testing
Required for:
•	approval orchestration
•	revision flows
•	event publishing / consumption
•	configuration resolution
•	attachment flows
________________________________________
14.3 Contract Testing
Required between:
•	Governance Service and object services
•	Role & Assignment Service and consumers
•	Configuration Service and all services
•	event producers and consumers
________________________________________
14.4 End-to-End Testing
Critical scenarios:
•	create process → create PFC → create SOP → approval → activation
•	assignment change → ownership resolution update
•	standard revision → impact analysis → re-approval → activation
________________________________________
15. Recommended Technical Backlog Themes
•	API gateway baseline
•	tenant propagation middleware
•	shared error library
•	shared event envelope contract
•	optimistic concurrency utilities
•	approval workflow engine
•	ownership resolution module
•	dependency graph service/projection
•	search projection pipeline
•	audit sink and query API
________________________________________
16. Relationship to Other Documents
This document should be used with:
•	04_System_Design.md
•	06_Pseudocode.md
•	07_Data_Contracts.md
•	08_Data_Schema.md
•	09_Event_Model.md
•	10_UX_Specification.md
________________________________________
17. Future AI Additions (Deferred)
Later AI addendum files may extend this document with:
•	AI recommendation endpoints
•	AI suggestion approval pattern
•	retrieval-augmented authoring flows
•	AI scoring and explainability APIs
•	async inference orchestration patterns
These are intentionally excluded from the current core technical runtime.

----- END FILE -----

