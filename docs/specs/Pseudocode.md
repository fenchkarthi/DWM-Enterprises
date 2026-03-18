----- START FILE: 06_Pseudocode.md -----
# Daily Work Management (DWM) Platform
## Pseudocode Specification

Version: 1.0
Architecture Style: Microservices
Scope: Core Platform – Standardization First

---

# 1. Purpose

This document provides implementation-oriented pseudocode for critical platform logic.

It is intended to help:

- backend developers
- architects
- QA automation engineers
- AI coding assistants

The pseudocode focuses on:

- ownership resolution
- role sheet composition
- assignment conflict handling
- PFC validation
- SOP validation
- revision creation
- impact analysis
- approval gating
- configuration resolution

---

# 2. Conventions

## 2.1 Naming
- functions use `camelCase`
- domain objects use `PascalCase`
- enums use uppercase

## 2.2 Return Structure
Recommended logical return object:

```text
{
  status: "SUCCESS|WARNING|ERROR",
  data: ...,
  errors: [...],
  warnings: [...]
}
2.3 Error Types
Common error codes:
•	OWNERSHIP_GAP
•	AMBIGUOUS_ASSIGNMENT
•	INVALID_CONTEXT
•	INVALID_DEPENDENCY
•	VERSION_CONFLICT
•	VALIDATION_FAILED
•	APPROVAL_INCOMPLETE
________________________________________
3. Configuration Resolution
3.1 Resolve Effective Configuration
function resolveEffectiveConfig(tenantId, moduleName, context = null):
    platformDefaults = configRepo.getPlatformDefaults(moduleName)
    tenantOverrides = configRepo.getTenantOverrides(tenantId, moduleName)

    effectiveConfig = merge(platformDefaults, tenantOverrides)

    if context is not null:
        contextOverrides = configRepo.getContextOverrides(tenantId, moduleName, context)
        effectiveConfig = merge(effectiveConfig, contextOverrides)

    return {
        status: "SUCCESS",
        data: effectiveConfig,
        errors: []
    }
________________________________________
3.2 Validate Required Context Fields
function validateContextFields(inputContext, enabledDimensions):
    errors = []

    for each dimension in enabledDimensions:
        if dimension.required == true and inputContext[dimension.name] is null:
            errors.add({
                code: "INVALID_CONTEXT",
                message: "Missing required context: " + dimension.name
            })

    if errors is not empty:
        return {
            status: "ERROR",
            data: null,
            errors: errors
        }

    return {
        status: "SUCCESS",
        data: true,
        errors: []
    }
________________________________________
4. Ownership Resolution
4.1 Resolve Effective Owner by Position and Context
function resolveEffectiveOwner(tenantId, ownerPositionId, context, evaluationDate):
    assignments = assignmentRepo.findActiveAssignments(
        tenantId = tenantId,
        positionId = ownerPositionId,
        evaluationDate = evaluationDate
    )

    if assignments.count == 0:
        publishEvent("OwnershipGapDetected", {
            tenantId: tenantId,
            ownerPositionId: ownerPositionId,
            context: context
        })

        return {
            status: "ERROR",
            data: null,
            errors: [{
                code: "OWNERSHIP_GAP",
                message: "No active assignment found for owner position"
            }]
        }

    filteredAssignments = filterAssignmentsByContext(assignments, context)

    if filteredAssignments.count == 0:
        publishEvent("OwnershipGapDetected", {
            tenantId: tenantId,
            ownerPositionId: ownerPositionId,
            context: context
        })

        return {
            status: "ERROR",
            data: null,
            errors: [{
                code: "OWNERSHIP_GAP",
                message: "No context-matching assignment found"
            }]
        }

    if filteredAssignments.count == 1:
        return {
            status: "SUCCESS",
            data: filteredAssignments[0].personId,
            errors: []
        }

    primaryAssignments = []
    for each assignment in filteredAssignments:
        if assignment.primaryFlag == true:
            primaryAssignments.add(assignment)

    if primaryAssignments.count == 1:
        return {
            status: "SUCCESS",
            data: primaryAssignments[0].personId,
            errors: []
        }

    return {
        status: "ERROR",
        data: null,
        errors: [{
            code: "AMBIGUOUS_ASSIGNMENT",
            message: "Multiple matching assignments found and primary assignment not resolvable"
        }]
    }
________________________________________
4.2 Filter Assignments by Context
function filterAssignmentsByContext(assignments, context):
    result = []

    for each assignment in assignments:
        if matchesContext(assignment.contextMap, context):
            result.add(assignment)

    return result
________________________________________
4.3 Match Assignment Context
function matchesContext(assignmentContext, requestedContext):
    for each key in requestedContext.keys:
        requestedValue = requestedContext[key]

        if requestedValue is null:
            continue

        assignmentValue = assignmentContext[key]

        if assignmentValue is not null and assignmentValue != requestedValue:
            return false

    return true
________________________________________
5. Role Sheet Composition
5.1 Compose Effective Role Responsibilities
function composeEffectiveRoleProfile(tenantId, positionId, personId, context, evaluationDate):
    enterpriseRole = roleSheetRepo.findActiveRoleSheet(
        tenantId = tenantId,
        level = "enterprise",
        positionId = null,
        context = null,
        evaluationDate = evaluationDate
    )

    siteRole = roleSheetRepo.findBestMatchingRoleSheet(
        tenantId = tenantId,
        level = "site",
        positionId = positionId,
        context = context,
        evaluationDate = evaluationDate
    )

    departmentRole = roleSheetRepo.findBestMatchingRoleSheet(
        tenantId = tenantId,
        level = "department",
        positionId = positionId,
        context = context,
        evaluationDate = evaluationDate
    )

    positionRole = roleSheetRepo.findBestMatchingRoleSheet(
        tenantId = tenantId,
        level = "position",
        positionId = positionId,
        context = context,
        evaluationDate = evaluationDate
    )

    overlay = overlayRepo.findActiveOverlay(
        tenantId = tenantId,
        personId = personId,
        positionId = positionId,
        context = context,
        evaluationDate = evaluationDate
    )

    effectiveProfile = {}
    effectiveProfile = mergeRoleSheet(effectiveProfile, enterpriseRole)
    effectiveProfile = mergeRoleSheet(effectiveProfile, siteRole)
    effectiveProfile = mergeRoleSheet(effectiveProfile, departmentRole)
    effectiveProfile = mergeRoleSheet(effectiveProfile, positionRole)
    effectiveProfile = applyOverlay(effectiveProfile, overlay)

    return {
        status: "SUCCESS",
        data: effectiveProfile,
        errors: []
    }
________________________________________
5.2 Merge Role Sheets
function mergeRoleSheet(baseProfile, roleSheet):
    if roleSheet is null:
        return baseProfile

    merged = clone(baseProfile)

    merged.purpose = prefer(roleSheet.purpose, merged.purpose)
    merged.responsibilities = mergeList(merged.responsibilities, roleSheet.responsibilities)
    merged.processRefs = mergeList(merged.processRefs, roleSheet.processRefs)
    merged.measureRefs = mergeList(merged.measureRefs, roleSheet.measureRefs)
    merged.authorityMatrix = mergeMap(merged.authorityMatrix, roleSheet.authorityMatrix)
    merged.competencies = mergeList(merged.competencies, roleSheet.competencies)

    return merged
________________________________________
5.3 Apply Responsibility Overlay
function applyOverlay(baseProfile, overlay):
    if overlay is null:
        return baseProfile

    profile = clone(baseProfile)

    for each change in overlay.changes:
        if change.action == "ADD":
            profile[change.field] = addValue(profile[change.field], change.newValue)

        else if change.action == "REMOVE":
            profile[change.field] = removeValue(profile[change.field], change.oldValue)

        else if change.action == "MODIFY":
            profile[change.field] = change.newValue

    return profile
________________________________________
6. Assignment Validation
6.1 Validate Assignment Creation
function validateAssignmentCreate(tenantId, personId, positionId, context, effectiveFrom, effectiveTo):
    errors = []

    person = personRepo.get(tenantId, personId)
    if person is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Person not found" })

    position = positionRepo.get(tenantId, positionId)
    if position is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Position not found" })

    if effectiveFrom is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Effective start date is required" })

    if effectiveTo is not null and effectiveTo < effectiveFrom:
        errors.add({ code: "VALIDATION_FAILED", message: "Effective end date cannot be before start date" })

    enabledDimensions = configService.getEnabledContextDimensions(tenantId)
    contextValidation = validateContextFields(context, enabledDimensions)
    if contextValidation.status == "ERROR":
        errors = errors + contextValidation.errors

    overlapCheck = assignmentRepo.findOverlaps(tenantId, personId, positionId, effectiveFrom, effectiveTo, context)
    if overlapCheck.count > 0:
        overlapAllowed = configService.getFlag(tenantId, "allow_multiple_active_assignments")
        if overlapAllowed != true:
            errors.add({
                code: "VALIDATION_FAILED",
                message: "Overlapping assignment detected"
            })

    if errors is not empty:
        return {
            status: "ERROR",
            data: null,
            errors: errors
        }

    return {
        status: "SUCCESS",
        data: true,
        errors: []
    }
________________________________________
7. Process Validation
7.1 Validate Process Activation
function validateProcessActivation(tenantId, processId):
    process = processRepo.get(tenantId, processId)
    errors = []
    warnings = []

    if process is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Process not found" })
        return { status: "ERROR", data: null, errors: errors }

    if process.ownerPositionId is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Owner position is mandatory" })

    if process.criticality == "HIGH":
        requireBackupOwner = configService.getFlag(tenantId, "require_backup_owner_for_critical_process")
        if requireBackupOwner == true and not processRepo.hasParticipantRole(processId, "backup_owner"):
            warnings.add({
                code: "VALIDATION_FAILED",
                message: "Backup owner is recommended/required for critical process"
            })

    if errors is not empty:
        return {
            status: "ERROR",
            data: null,
            errors: errors,
            warnings: warnings
        }

    return {
        status: "SUCCESS",
        data: true,
        errors: [],
        warnings: warnings
    }
________________________________________
8. PFC Validation
8.1 Validate PFC Structure
function validatePFCStructure(tenantId, pfcId):
    pfc = pfcRepo.get(tenantId, pfcId)
    nodes = pfcRepo.getNodes(pfcId)
    connectors = pfcRepo.getConnectors(pfcId)

    errors = []
    warnings = []

    if pfc is null:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "PFC not found" }]
        }

    startCount = countNodesByType(nodes, "Start")
    endCount = countNodesByType(nodes, "End")

    if startCount != 1:
        errors.add({
            code: "VALIDATION_FAILED",
            message: "PFC must contain exactly one Start node"
        })

    if endCount < 1:
        errors.add({
            code: "VALIDATION_FAILED",
            message: "PFC must contain at least one End node"
        })

    nodeIds = setOfNodeIds(nodes)

    for each connector in connectors:
        if connector.fromNodeId not in nodeIds:
            errors.add({
                code: "INVALID_DEPENDENCY",
                message: "Connector source node does not exist"
            })

        if connector.toNodeId not in nodeIds:
            errors.add({
                code: "INVALID_DEPENDENCY",
                message: "Connector target node does not exist"
            })

    orphanNodes = findOrphanNodes(nodes, connectors)
    if orphanNodes.count > 0:
        errors.add({
            code: "VALIDATION_FAILED",
            message: "PFC contains orphan nodes"
        })

    requireResponsibilities = configService.getFlag(tenantId, "require_responsible_position_for_pfc_nodes")
    if requireResponsibilities == true:
        for each node in nodes:
            if node.nodeType in ["Activity", "Inspection", "Handoff"] and node.responsiblePositionId is null:
                warnings.add({
                    code: "VALIDATION_FAILED",
                    message: "PFC node missing responsible position: " + node.nodeCode
                })

    if errors is not empty:
        return {
            status: "ERROR",
            data: null,
            errors: errors,
            warnings: warnings
        }

    return {
        status: "SUCCESS",
        data: true,
        errors: [],
        warnings: warnings
    }
________________________________________
8.2 Find Orphan Nodes
function findOrphanNodes(nodes, connectors):
    connectedNodeIds = newSet()

    for each connector in connectors:
        connectedNodeIds.add(connector.fromNodeId)
        connectedNodeIds.add(connector.toNodeId)

    result = []
    for each node in nodes:
        if node.nodeType == "Start" or node.nodeType == "End":
            continue

        if node.pfcNodeId not in connectedNodeIds:
            result.add(node)

    return result
________________________________________
9. SOP Validation
9.1 Validate SOP Submission
function validateSOPSubmission(tenantId, sopId):
    sop = sopRepo.get(tenantId, sopId)
    steps = sopRepo.getSteps(sopId)

    errors = []
    warnings = []

    if sop is null:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "SOP not found" }]
        }

    if sop.ownerPositionId is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Owner position is required" })

    requireReviewer = configService.getFlag(tenantId, "require_reviewer_for_sop")
    if requireReviewer == true and sop.reviewerPositionId is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Reviewer position is required" })

    requireApprover = configService.getFlag(tenantId, "require_approver_for_sop")
    if requireApprover == true and sop.approverPositionId is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Approver position is required" })

    if steps.count == 0:
        errors.add({ code: "VALIDATION_FAILED", message: "SOP must have at least one step" })

    sequenceErrors = validateStepSequence(steps)
    errors = errors + sequenceErrors

    requireMeasure = configService.getFlag(tenantId, "require_measure_for_active_sop")
    if requireMeasure == true:
        linkedMeasures = measureRepo.countMeasuresLinkedToSOP(sopId)
        if linkedMeasures == 0:
            warnings.add({
                code: "VALIDATION_FAILED",
                message: "No measures linked to SOP"
            })

    requireEvidenceForCriticalSteps = configService.getFlag(tenantId, "require_evidence_for_critical_steps")
    if requireEvidenceForCriticalSteps == true:
        for each step in steps:
            if isCriticalStep(step) and isEmpty(step.evidenceRequirement):
                warnings.add({
                    code: "VALIDATION_FAILED",
                    message: "Critical step missing evidence requirement: step " + step.sequenceNo
                })

    if errors is not empty:
        return {
            status: "ERROR",
            data: null,
            errors: errors,
            warnings: warnings
        }

    return {
        status: "SUCCESS",
        data: true,
        errors: [],
        warnings: warnings
    }
________________________________________
9.2 Validate Step Sequence
function validateStepSequence(steps):
    errors = []
    seen = newSet()

    for each step in steps:
        if step.sequenceNo in seen:
            errors.add({
                code: "VALIDATION_FAILED",
                message: "Duplicate step sequence number: " + step.sequenceNo
            })
        else:
            seen.add(step.sequenceNo)

    return errors
________________________________________
9.3 Determine Critical Step
function isCriticalStep(step):
    if step.safetyNote is not null and step.safetyNote != "":
        return true

    if step.qualityNote is not null and step.qualityNote != "":
        return true

    if step.evidenceRequirement is not null and step.evidenceRequirement.criticality == "HIGH":
        return true

    return false
________________________________________
10. Measure Validation
10.1 Validate Measure Publish
function validateMeasurePublish(tenantId, measureId):
    measure = measureRepo.get(tenantId, measureId)
    targets = measureRepo.getTargets(measureId)
    links = measureRepo.getLinks(measureId)

    errors = []
    warnings = []

    if measure is null:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "Measure not found" }]
        }

    if measure.measureType is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Measure type is required" })

    if measure.ownerPositionId is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Owner position is required" })

    if measure.sourceType is null:
        errors.add({ code: "VALIDATION_FAILED", message: "Source type is required" })

    requireLinks = configService.getFlag(tenantId, "require_measure_link_before_publish")
    if requireLinks == true and links.count == 0:
        errors.add({ code: "VALIDATION_FAILED", message: "Measure must be linked before publish" })

    for each target in targets:
        if target.lowerLimit is not null and target.upperLimit is not null:
            if target.lowerLimit > target.upperLimit:
                errors.add({
                    code: "VALIDATION_FAILED",
                    message: "Target lower limit cannot exceed upper limit"
                })

    if errors is not empty:
        return {
            status: "ERROR",
            data: null,
            errors: errors,
            warnings: warnings
        }

    return {
        status: "SUCCESS",
        data: true,
        errors: [],
        warnings: warnings
    }
________________________________________
11. Approval Gating
11.1 Submit Object for Approval
function submitObjectForApproval(tenantId, objectType, objectId, actorId):
    objectState = objectRepo.getLifecycleState(tenantId, objectType, objectId)

    if objectState is null:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "Object not found" }]
        }

    if objectState not in ["DRAFT", "REWORK"]:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "Object is not in a submittable state" }]
        }

    validation = runSubmissionValidation(tenantId, objectType, objectId)
    if validation.status == "ERROR":
        return validation

    workflowPolicy = governanceRepo.resolveWorkflowPolicy(tenantId, objectType)
    if workflowPolicy is null:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "No workflow policy found" }]
        }

    approvalRequest = governanceRepo.createApprovalRequest(
        tenantId = tenantId,
        objectType = objectType,
        objectId = objectId,
        actorId = actorId,
        workflowPolicy = workflowPolicy
    )

    objectRepo.updateLifecycleState(tenantId, objectType, objectId, "SUBMITTED")

    publishEvent("ApprovalRequested", {
        tenantId: tenantId,
        objectType: objectType,
        objectId: objectId,
        approvalRequestId: approvalRequest.approvalRequestId
    })

    return {
        status: "SUCCESS",
        data: approvalRequest.approvalRequestId,
        errors: [],
        warnings: validation.warnings
    }
________________________________________
11.2 Run Submission Validation
function runSubmissionValidation(tenantId, objectType, objectId):
    if objectType == "PROCESS":
        return validateProcessActivation(tenantId, objectId)

    if objectType == "PFC":
        return validatePFCStructure(tenantId, objectId)

    if objectType == "SOP":
        return validateSOPSubmission(tenantId, objectId)

    if objectType == "MEASURE":
        return validateMeasurePublish(tenantId, objectId)

    return {
        status: "ERROR",
        data: null,
        errors: [{ code: "VALIDATION_FAILED", message: "Unsupported object type for submission" }]
    }
________________________________________
11.3 Approve Workflow Step
function approveWorkflowStep(tenantId, approvalRequestId, actorId, decision, comments):
    approval = governanceRepo.getApprovalRequest(tenantId, approvalRequestId)

    if approval is null:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "Approval request not found" }]
        }

    activeStep = governanceRepo.getActiveStep(approvalRequestId)
    if activeStep is null:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "No active approval step" }]
        }

    if not authorizationService.isActorAuthorizedForStep(actorId, activeStep):
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "Actor is not authorized for this step" }]
        }

    governanceRepo.recordDecision(activeStep.approvalStepId, actorId, decision, comments)

    if decision == "REJECT":
        governanceRepo.closeApprovalRequest(approvalRequestId, "REJECTED")
        objectRepo.updateLifecycleState(tenantId, approval.objectType, approval.objectId, "REWORK")
        publishEvent("ApprovalRejected", {
            tenantId: tenantId,
            objectType: approval.objectType,
            objectId: approval.objectId,
            approvalRequestId: approvalRequestId
        })

        return {
            status: "SUCCESS",
            data: "REJECTED",
            errors: []
        }

    if governanceRepo.hasNextStep(approvalRequestId):
        governanceRepo.activateNextStep(approvalRequestId)
        publishEvent("ApprovalStepAdvanced", {
            tenantId: tenantId,
            approvalRequestId: approvalRequestId
        })

        return {
            status: "SUCCESS",
            data: "NEXT_STEP_ACTIVATED",
            errors: []
        }

    governanceRepo.closeApprovalRequest(approvalRequestId, "APPROVED")
    objectRepo.updateLifecycleState(tenantId, approval.objectType, approval.objectId, "APPROVED")

    publishEvent("ApprovalCompleted", {
        tenantId: tenantId,
        objectType: approval.objectType,
        objectId: approval.objectId,
        approvalRequestId: approvalRequestId
    })

    return {
        status: "SUCCESS",
        data: "APPROVED",
        errors: []
    }
________________________________________
12. Revision Logic
12.1 Create Draft Revision from Active Version
function createRevisionDraft(tenantId, objectType, objectId, reasonType, reasonText, actorId):
    activeVersion = versionRepo.getActiveVersion(tenantId, objectType, objectId)

    if activeVersion is null:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "No active version found" }]
        }

    existingDraft = versionRepo.findOpenDraftRevision(tenantId, objectType, objectId)
    allowMultipleDrafts = configService.getFlag(tenantId, "allow_multiple_draft_revisions")

    if existingDraft is not null and allowMultipleDrafts != true:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VERSION_CONFLICT", message: "Open draft revision already exists" }]
        }

    revisionRequest = governanceRepo.createRevisionRequest(
        tenantId = tenantId,
        objectType = objectType,
        objectId = objectId,
        reasonType = reasonType,
        reasonText = reasonText,
        actorId = actorId
    )

    draftVersion = versionRepo.cloneVersionToDraft(
        tenantId = tenantId,
        objectType = objectType,
        objectId = objectId,
        sourceVersion = activeVersion,
        revisionRequestId = revisionRequest.revisionRequestId
    )

    publishEvent("RevisionDraftCreated", {
        tenantId: tenantId,
        objectType: objectType,
        objectId: objectId,
        revisionRequestId: revisionRequest.revisionRequestId,
        draftVersionId: draftVersion.standardVersionId
    })

    return {
        status: "SUCCESS",
        data: {
            revisionRequestId: revisionRequest.revisionRequestId,
            draftVersionId: draftVersion.standardVersionId
        },
        errors: []
    }
________________________________________
12.2 Activate Approved Revision
function activateApprovedRevision(tenantId, objectType, objectId, draftVersionId):
    approvalState = objectRepo.getLifecycleState(tenantId, objectType, objectId)

    if approvalState != "APPROVED":
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "APPROVAL_INCOMPLETE", message: "Object is not approved for activation" }]
        }

    impactResult = runImpactAnalysis(tenantId, objectType, objectId)
    if impactResult.status == "ERROR":
        return impactResult

    if containsBlockingImpact(impactResult.data):
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "INVALID_DEPENDENCY", message: "Blocking impact prevents activation" }]
        }

    currentActive = versionRepo.getActiveVersion(tenantId, objectType, objectId)
    if currentActive is not null:
        versionRepo.supersedeVersion(currentActive.standardVersionId)

    versionRepo.activateVersion(draftVersionId)
    objectRepo.updateLifecycleState(tenantId, objectType, objectId, "EFFECTIVE")

    publishEvent("StandardActivated", {
        tenantId: tenantId,
        objectType: objectType,
        objectId: objectId,
        versionId: draftVersionId
    })

    return {
        status: "SUCCESS",
        data: draftVersionId,
        errors: []
    }
________________________________________
13. Change Impact Analysis
13.1 Run Impact Analysis
function runImpactAnalysis(tenantId, objectType, objectId):
    dependencies = dependencyRepo.getDependencies(tenantId, objectType, objectId)

    impactedObjects = []
    highestSeverity = "INFORMATIONAL"

    for each dependency in dependencies:
        impact = evaluateDependencyImpact(tenantId, objectType, objectId, dependency)
        impactedObjects.add(impact)

        if severityRank(impact.severity) > severityRank(highestSeverity):
            highestSeverity = impact.severity

    impactReport = {
        objectType: objectType,
        objectId: objectId,
        impacts: impactedObjects,
        highestSeverity: highestSeverity
    }

    return {
        status: "SUCCESS",
        data: impactReport,
        errors: []
    }
________________________________________
13.2 Evaluate Dependency Impact
function evaluateDependencyImpact(tenantId, sourceObjectType, sourceObjectId, dependency):
    if sourceObjectType == "PROCESS" and dependency.targetType == "PFC":
        return {
            targetType: "PFC",
            targetId: dependency.targetId,
            severity: "REVIEW_REQUIRED",
            action: "Review linked PFC for process changes"
        }

    if sourceObjectType == "PFC" and dependency.targetType == "SOP":
        return {
            targetType: "SOP",
            targetId: dependency.targetId,
            severity: "REVIEW_REQUIRED",
            action: "Review SOP mappings and step sequence"
        }

    if sourceObjectType == "SOP" and dependency.targetType == "MEASURE":
        return {
            targetType: "MEASURE",
            targetId: dependency.targetId,
            severity: "APPROVAL_REQUIRED",
            action: "Review measure linkage and thresholds"
        }

    if sourceObjectType == "POSITION" and dependency.targetType == "PROCESS":
        return {
            targetType: "PROCESS",
            targetId: dependency.targetId,
            severity: "APPROVAL_REQUIRED",
            action: "Review owner position reassignment"
        }

    return {
        targetType: dependency.targetType,
        targetId: dependency.targetId,
        severity: "INFORMATIONAL",
        action: "No explicit rule matched; manual review if needed"
    }
________________________________________
13.3 Check Blocking Impact
function containsBlockingImpact(impactReport):
    for each impact in impactReport.impacts:
        if impact.severity == "ACTIVATION_BLOCKED":
            return true

    return false
________________________________________
13.4 Severity Ranking
function severityRank(severity):
    if severity == "INFORMATIONAL":
        return 1
    if severity == "REVIEW_REQUIRED":
        return 2
    if severity == "APPROVAL_REQUIRED":
        return 3
    if severity == "ACTIVATION_BLOCKED":
        return 4

    return 0
________________________________________
14. Version Conflict Handling
14.1 Update with Optimistic Concurrency
function updateObjectWithVersionCheck(objectRepo, objectId, clientVersion, updatePayload):
    currentObject = objectRepo.getById(objectId)

    if currentObject is null:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VALIDATION_FAILED", message: "Object not found" }]
        }

    if currentObject.versionNo != clientVersion:
        return {
            status: "ERROR",
            data: null,
            errors: [{ code: "VERSION_CONFLICT", message: "Object version mismatch" }]
        }

    updated = objectRepo.update(objectId, updatePayload, newVersion = clientVersion + 1)

    return {
        status: "SUCCESS",
        data: updated,
        errors: []
    }
________________________________________
15. Event Publishing Helpers
15.1 Publish Domain Event
function publishEvent(eventType, payload):
    eventEnvelope = {
        eventId: generateUuid(),
        eventType: eventType,
        occurredAt: nowUtc(),
        correlationId: requestContext.correlationId,
        requestId: requestContext.requestId,
        tenantId: requestContext.tenantId,
        actorId: requestContext.actorId,
        payload: payload
    }

    eventBus.publish(eventEnvelope)
________________________________________
15.2 Idempotent Event Handling
function handleEventIdempotently(eventEnvelope, handlerFunction):
    if eventStore.hasProcessed(eventEnvelope.eventId):
        return {
            status: "SUCCESS",
            data: "ALREADY_PROCESSED",
            errors: []
        }

    handlerFunction(eventEnvelope)
    eventStore.markProcessed(eventEnvelope.eventId)

    return {
        status: "SUCCESS",
        data: "PROCESSED",
        errors: []
    }
________________________________________
16. Search Projection Refresh
16.1 Refresh Standard Search Projection
function refreshStandardSearchProjection(eventEnvelope):
    objectType = eventEnvelope.payload.objectType
    objectId = eventEnvelope.payload.objectId
    tenantId = eventEnvelope.tenantId

    currentData = readObjectSnapshotForProjection(tenantId, objectType, objectId)

    searchProjectionRepo.upsert({
        tenantId: tenantId,
        objectType: objectType,
        objectId: objectId,
        searchableText: buildSearchText(currentData),
        status: currentData.status,
        updatedAt: nowUtc()
    })
________________________________________
17. Utility Functions
17.1 Prefer Non-Null Value
function prefer(primaryValue, fallbackValue):
    if primaryValue is not null and primaryValue != "":
        return primaryValue

    return fallbackValue
________________________________________
17.2 Merge Unique List
function mergeList(baseList, incomingList):
    if baseList is null:
        baseList = []

    if incomingList is null:
        return baseList

    result = clone(baseList)

    for each item in incomingList:
        if item not in result:
            result.add(item)

    return result
________________________________________
17.3 Merge Map with Override
function mergeMap(baseMap, incomingMap):
    if baseMap is null:
        baseMap = {}

    if incomingMap is null:
        return baseMap

    result = clone(baseMap)

    for each key in incomingMap.keys:
        result[key] = incomingMap[key]

    return result
________________________________________
18. Suggested Test Coverage by Function
Function	Test Focus
resolveEffectiveOwner	no assignment, single match, multiple match, primary selection
composeEffectiveRoleProfile	inheritance order, overlay override
validateAssignmentCreate	missing context, overlap handling
validatePFCStructure	start/end/orphan/connectors
validateSOPSubmission	missing owner, no steps, critical evidence
validateMeasurePublish	invalid limits, missing owner, missing link
submitObjectForApproval	invalid state, missing workflow, success path
approveWorkflowStep	unauthorized user, next step, reject, final approval
createRevisionDraft	active version exists, duplicate draft
runImpactAnalysis	dependency severity mapping
________________________________________
19. Relationship to Other Documents
This document should be used with:
•	04_System_Design.md
•	05_Technical_Specification.md
•	07_Data_Contracts.md
•	08_Data_Schema.md
•	09_Event_Model.md
________________________________________
20. Future AI Phase Extensions (Deferred)
Later AI addendum files may extend pseudocode for:
•	SOP draft suggestion generation
•	measure suggestion ranking
•	anomaly pattern scoring
•	RCA suggestion logic
•	AI explanation packaging
These are intentionally excluded from the core runtime logic.

----- END FILE -----

