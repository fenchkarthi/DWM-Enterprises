----- START FILE: 09_Event_Model.md -----
# Daily Work Management (DWM) Platform
## Event Model

Version: 1.0
Architecture Style: Microservices
Scope: Core Platform – Standardization First

---

# 1. Purpose

This document defines the event-driven interaction model for the DWM platform.

It covers:

- event taxonomy
- canonical event envelope
- event producers and consumers
- lifecycle events
- integration events vs internal domain events
- ordering and idempotency rules
- retry and dead-letter behavior
- suggested topics / streams

This document is intended for:

- solution architects
- backend engineers
- integration developers
- SRE / platform teams
- QA automation engineers

---

# 2. Event Model Principles

## 2.1 Events Reduce Coupling

Events are used to notify other services that a business fact has occurred.

Examples:
- ProcessCreated
- PFCApproved
- SOPApproved
- StandardActivated
- OwnershipGapDetected

Services should react to events instead of directly querying or mutating each other wherever eventual consistency is acceptable.

---

## 2.2 Domain Events Represent Facts

An event must describe **something that happened**, not a command to do something.

Correct:
- SOPApproved
- AssignmentActivated

Incorrect:
- ApproveSOPNow
- UpdateProjectionPlease

---

## 2.3 Canonical Envelope

All published events must follow a common envelope so consumers can process them consistently.

---

## 2.4 At-Least-Once Delivery

The platform assumes at-least-once delivery semantics.

Therefore:
- consumers must be idempotent
- duplicate deliveries must be safe
- event handlers must use processed-event tracking

---

## 2.5 Tenant-Aware Events

Every event must carry tenant context.

---

## 2.6 Event Versioning

Events must be schema-versioned over time.

Additive changes are preferred.

---

# 3. Event Categories

## 3.1 Master Data Events
Events related to foundational entities.

Examples:
- OrganizationUnitCreated
- PositionCreated
- RoleSheetApproved
- PersonCreated
- AssignmentActivated

---

## 3.2 Process & Standardization Events
Events related to operational standards.

Examples:
- ProcessCreated
- PFCCreated
- PFCApproved
- SOPCreated
- SOPApproved
- StandardActivated
- StandardSuperseded

---

## 3.3 Measurement Events
Events related to measures and thresholds.

Examples:
- MeasureCreated
- MeasurePublished
- MeasureTargetUpdated
- MeasureLinked

---

## 3.4 Governance Events
Events related to workflows and controlled changes.

Examples:
- ApprovalRequested
- ApprovalStepAdvanced
- ApprovalCompleted
- ApprovalRejected
- RevisionDraftCreated
- ImpactAnalysisGenerated

---

## 3.5 Exception / Integrity Events
Events related to issues and system inconsistencies.

Examples:
- OwnershipGapDetected
- AssignmentAmbiguityDetected
- DependencyValidationFailed
- VersionConflictDetected

---

## 3.6 Projection / Notification Trigger Events
Events consumed for UI refresh, projections, or notifications.

Examples:
- StandardActivated
- ApprovalRequested
- OwnershipGapDetected

---

# 4. Canonical Event Envelope

All events must use the following logical envelope.

```json
{
  "eventId": "EVT-1001",
  "eventType": "SOPApproved",
  "eventSchemaVersion": 1,
  "occurredAt": "2026-03-12T11:30:00Z",
  "tenantId": "TEN-001",
  "correlationId": "CORR-20001",
  "requestId": "REQ-10001",
  "actorId": "PER-2001",
  "producerService": "governance-service",
  "aggregateType": "SOP",
  "aggregateId": "SOP-1001",
  "aggregateVersion": 2,
  "payload": {}
}
________________________________________
5. Envelope Field Definitions
Field	Meaning
eventId	globally unique event id
eventType	business event name
eventSchemaVersion	version of payload schema
occurredAt	event occurrence timestamp
tenantId	tenant scope
correlationId	cross-service trace id
requestId	originating request id
actorId	person/system initiating action
producerService	service publishing the event
aggregateType	business object type
aggregateId	business object identifier
aggregateVersion	version of aggregate when event was emitted
payload	event-specific business data
________________________________________
6. Event Taxonomy by Domain
6.1 Organization Domain Events
OrganizationUnitCreated
Published when a new org unit is created.
Payload example:
{
  "orgUnitId": "ORG-1001",
  "orgUnitCode": "DEPT-ASM",
  "orgUnitType": "DEPARTMENT",
  "parentOrgUnitId": "ORG-PLANT-01",
  "activeFlag": true
}
Consumers:
•	Role & Assignment Service
•	search/index projection
•	audit service
________________________________________
OrganizationUnitUpdated
Published when org metadata changes.
Consumers:
•	Role & Assignment Service
•	search projection
•	audit service
________________________________________
OrganizationUnitActivated
Published when org unit becomes active.
Consumers:
•	Position and assignment validation workflows
•	notification service
•	audit service
________________________________________
OrganizationUnitDeactivated
Published when org unit is deactivated.
Consumers:
•	Role & Assignment Service
•	Process Registry Service
•	Governance Service
•	notification service
________________________________________
6.2 Role & Assignment Domain Events
PositionCreated
Payload:
{
  "positionId": "POS-1001",
  "positionCode": "POS-PRD-SUP",
  "positionName": "Production Supervisor",
  "positionScopeType": "GLOBAL_TEMPLATE",
  "orgUnitId": "DEPT-PRD"
}
Consumers:
•	Process Registry Service
•	Standardization Service
•	Measures Service
•	search projection
•	audit service
________________________________________
RoleSheetDraftCreated
Consumers:
•	Governance Service
•	search projection
•	audit service
________________________________________
RoleSheetApproved
Consumers:
•	Process Registry Service
•	Measures Service
•	effective role profile projection
•	notification service
•	audit service
________________________________________
PersonCreated
Consumers:
•	Assignment workflows
•	search projection
•	audit service
________________________________________
AssignmentCreated
Consumers:
•	ownership resolution projection
•	audit service
________________________________________
AssignmentActivated
Payload:
{
  "assignmentId": "ASN-1001",
  "personId": "PER-1001",
  "positionId": "POS-1001",
  "assignmentType": "PERMANENT",
  "primaryFlag": true,
  "context": {
    "siteId": "SITE-CHN",
    "lineId": "LINE-01",
    "shiftId": "SHIFT-DAY"
  }
}
Consumers:
•	effective owner projection
•	Process Registry Service (optional cache refresh)
•	Standardization Service (optional owner display cache)
•	notification service
•	audit service
________________________________________
AssignmentDeactivated
Consumers:
•	effective owner projection
•	Governance Service
•	notification service
•	audit service
________________________________________
ResponsibilityOverlayActivated
Consumers:
•	effective role profile projection
•	audit service
________________________________________
DelegationActivated
Consumers:
•	approval routing logic
•	effective owner projection
•	notification service
•	audit service
________________________________________
OwnershipGapDetected
Payload:
{
  "positionId": "POS-1001",
  "context": {
    "siteId": "SITE-CHN",
    "lineId": "LINE-01",
    "shiftId": "SHIFT-DAY"
  },
  "reason": "No active assignment found"
}
Consumers:
•	notification service
•	governance monitoring
•	dashboard projection
•	audit service
________________________________________
AssignmentAmbiguityDetected
Consumers:
•	notification service
•	admin workbench projection
•	audit service
________________________________________
6.3 Process Registry Domain Events
ProcessCreated
Payload:
{
  "processId": "PRC-1001",
  "processCode": "PRC-ASM-01",
  "processName": "Assembly Line Operation",
  "ownerPositionId": "POS-1001",
  "criticality": "HIGH",
  "status": "DRAFT"
}
Consumers:
•	Standardization Service
•	Measures Service
•	search projection
•	audit service
________________________________________
ProcessUpdated
Consumers:
•	Standardization Service
•	Measures Service
•	impact analysis projection
•	audit service
________________________________________
ProcessActivated
Consumers:
•	Standardization Service
•	runtime preparation projection
•	notification service
•	audit service
________________________________________
ProcessParticipantAdded
Consumers:
•	Governance Service
•	Standardization Service
•	audit service
________________________________________
6.4 Standardization Domain Events
PFCCreated
Consumers:
•	search projection
•	audit service
________________________________________
PFCNodeAdded
Consumers:
•	dependency graph projection
•	audit service
________________________________________
PFCApproved
Payload:
{
  "pfcId": "PFC-1001",
  "processId": "PRC-1001",
  "versionNo": 1,
  "status": "APPROVED"
}
Consumers:
•	Standardization dependency projection
•	notification service
•	audit service
________________________________________
SOPCreated
Consumers:
•	search projection
•	audit service
________________________________________
SOPStepAdded
Consumers:
•	dependency graph projection
•	audit service
________________________________________
SOPApproved
Payload:
{
  "sopId": "SOP-1001",
  "processId": "PRC-1001",
  "versionNo": 1,
  "status": "APPROVED"
}
Consumers:
•	Measures Service
•	runtime standard package projection
•	notification service
•	audit service
________________________________________
StandardActivated
Payload:
{
  "objectType": "SOP",
  "objectId": "SOP-1001",
  "versionNo": 1,
  "effectiveFrom": "2026-05-01"
}
Consumers:
•	runtime package projection
•	search projection
•	notification service
•	audit service
________________________________________
StandardSuperseded
Consumers:
•	runtime package projection
•	historical lineage projection
•	audit service
________________________________________
StandardAttachmentUploaded
Consumers:
•	document indexing
•	audit service
________________________________________
DependencyValidationFailed
Consumers:
•	notification service
•	governance monitoring
•	audit service
________________________________________
6.5 Measures Domain Events
MeasureCreated
Consumers:
•	search projection
•	audit service
________________________________________
MeasureLinked
Payload:
{
  "measureId": "MEA-1001",
  "linkedObjectType": "SOP_STEP",
  "linkedObjectId": "SOPS-1001",
  "linkScopeType": "PRIMARY"
}
Consumers:
•	dependency graph projection
•	runtime package projection
•	audit service
________________________________________
MeasureTargetUpdated
Consumers:
•	runtime monitoring config
•	audit service
________________________________________
MeasurePublished
Consumers:
•	runtime package projection
•	search projection
•	notification service
•	audit service
________________________________________
6.6 Governance Domain Events
ApprovalRequested
Payload:
{
  "approvalRequestId": "APR-1001",
  "objectType": "SOP",
  "objectId": "SOP-1001",
  "status": "PENDING_REVIEW"
}
Consumers:
•	notification service
•	approval inbox projection
•	audit service
________________________________________
ApprovalStepAdvanced
Consumers:
•	notification service
•	approval inbox projection
•	audit service
________________________________________
ApprovalCompleted
Consumers:
•	object-owning service
•	notification service
•	audit service
________________________________________
ApprovalRejected
Consumers:
•	object-owning service
•	notification service
•	audit service
________________________________________
RevisionDraftCreated
Consumers:
•	notification service
•	search projection
•	audit service
________________________________________
ImpactAnalysisGenerated
Consumers:
•	notification service
•	impact dashboard projection
•	audit service
________________________________________
7. Producer / Consumer Matrix
Event	Producer	Consumers
OrganizationUnitCreated	organization-service	role-assignment, search, audit
PositionCreated	role-assignment-service	process-registry, standardization, measures, search, audit
RoleSheetApproved	role-assignment-service	process-registry, measures, projections, audit
AssignmentActivated	role-assignment-service	owner-projection, notifications, audit
OwnershipGapDetected	role-assignment-service	notifications, governance dashboards, audit
ProcessCreated	process-registry-service	standardization, measures, search, audit
PFCApproved	standardization-service	dependency projection, notifications, audit
SOPApproved	standardization-service	measures, runtime package projection, notifications, audit
StandardActivated	standardization-service	runtime projection, search, notifications, audit
MeasurePublished	measures-service	runtime projection, search, notifications, audit
ApprovalRequested	governance-service	notifications, approval inbox projection, audit
ApprovalCompleted	governance-service	object owner service, notifications, audit
RevisionDraftCreated	governance-service / object service	notifications, search, audit
________________________________________
8. Suggested Topics / Streams
Suggested messaging topics (illustrative naming):
•	org.events
•	role.events
•	assignment.events
•	process.events
•	standardization.events
•	measure.events
•	governance.events
•	notification.events
•	audit.events
If finer partitioning is needed:
•	standardization.pfc.events
•	standardization.sop.events
•	governance.approval.events
Recommendation:
Start coarse, partition later only if throughput requires it.
________________________________________
9. Ordering Rules
9.1 Aggregate-Level Ordering
Ordering should be preserved per aggregate where possible.
Examples:
•	SOPCreated → SOPApproved → StandardActivated
•	AssignmentCreated → AssignmentActivated → AssignmentDeactivated
Use:
•	aggregate_id as partition key where broker supports it
________________________________________
9.2 Cross-Aggregate Ordering
Do not assume strict ordering across different aggregates.
Example:
A ProcessUpdated event and a PositionUpdated event may arrive in different orders.
Consumers must tolerate this.
________________________________________
10. Idempotency Rules
10.1 Consumer Idempotency
Every consumer must safely handle duplicate events.
Recommended strategies:
•	processed_event table
•	aggregate version checks
•	natural business idempotency keys
________________________________________
10.2 Idempotent Processing Pattern
Consumer algorithm:
1.	check if eventId already processed
2.	if yes, ignore
3.	else process
4.	mark processed
________________________________________
11. Retry and Dead-Letter Behavior
11.1 Retry Policy
Recommended:
•	transient errors: retry with backoff
•	validation/business errors: no retry
•	dependency unavailable: retry limited times
Suggested backoff:
•	1st retry: 5 sec
•	2nd retry: 30 sec
•	3rd retry: 2 min
•	then dead-letter
________________________________________
11.2 Dead-Letter Queue
Events that cannot be processed after retry threshold should move to DLQ.
DLQ processing requirements:
•	visible in operational dashboard
•	manually replayable
•	linked to original eventId and reason
________________________________________
12. Event Failure Classification
Transient Failures
Examples:
•	broker/network issues
•	downstream API temporarily unavailable
•	temporary DB connection issue
Action:
•	retry
________________________________________
Permanent Failures
Examples:
•	invalid schema
•	unknown mandatory field missing
•	event references deleted/invalid aggregate
•	consumer bug for unsupported event version
Action:
•	send to DLQ
•	alert engineering / support
________________________________________
13. Projection Update Model
Many consumers only update read models or projections.
Examples:
•	effective ownership projection
•	standard lineage projection
•	approval inbox projection
•	search index projection
Projection consumers should:
•	be idempotent
•	tolerate delayed or duplicate events
•	rebuild from source events / snapshots when needed
________________________________________
14. Event Versioning Strategy
14.1 Envelope Version
Envelope structure should remain stable.
14.2 Payload Version
Use eventSchemaVersion.
Rules:
•	additive fields preferred
•	avoid removing/renaming required fields in same major version
•	consumers should ignore unknown fields
•	breaking change requires new schema version and rollout plan
________________________________________
15. Security and Compliance for Events
All events must include tenant scope.
Sensitive data guidelines:
•	avoid sending unnecessary PII in payloads
•	prefer identifiers over full personal detail
•	encrypt broker traffic
•	restrict topic access by service identity
•	log access to DLQ replay tools
________________________________________
16. Event Storage and Retention
16.1 Operational Retention
Broker retention depends on platform capability and replay needs.
Suggested:
•	standard business topics: 7–30 days
•	critical audit topics: longer or persisted externally
16.2 Durable Audit
Important events must also be persisted to audit storage.
Use Audit & Traceability Service for:
•	durable long-term storage
•	search and investigation
•	replay support metadata
________________________________________
17. Event-Driven Scenarios
17.1 Standard Activation Scenario
1.	Governance Service completes approval
2.	Standardization Service activates version
3.	Standardization Service publishes StandardActivated
4.	Runtime projection consumes event
5.	Search projection refreshes record
6.	Notification service sends activation notices
7.	Audit service stores event
________________________________________
17.2 Ownership Gap Scenario
1.	Assignment resolution runs for owner position
2.	No matching assignment is found
3.	Role & Assignment Service publishes OwnershipGapDetected
4.	Notification service alerts admin / manager
5.	Governance dashboard projection records issue
6.	Audit service stores trace
________________________________________
17.3 Revision Scenario
1.	User initiates revision
2.	Governance / object service creates draft
3.	RevisionDraftCreated published
4.	Impact analysis runs
5.	ImpactAnalysisGenerated published
6.	Reviewers are notified
7.	Approval proceeds
________________________________________
18. Recommended Monitoring Metrics for Event System
Track at minimum:
•	events published per topic
•	consumer lag
•	retry count
•	DLQ count
•	duplicate event count
•	average projection refresh latency
•	failed event processing count by consumer
•	event processing duration p95
________________________________________
19. Relationship to Other Documents
This document should be read with:
•	02_Architecture_Overview.md
•	04_System_Design.md
•	05_Technical_Specification.md
•	07_Data_Contracts.md
•	08_Data_Schema.md
________________________________________
20. Future AI Phase Extensions (Deferred)
Later AI addendum files may add events such as:
•	AISuggestionGenerated
•	AIRecommendationAccepted
•	AIRecommendationRejected
•	AIInferenceFailed
•	AIExplanationRequested
•	KnowledgeIndexUpdated
These are intentionally excluded from the core event model for Phase 1.

----- END FILE -----

