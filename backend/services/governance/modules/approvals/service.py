from uuid import UUID
from dwm_shared.models.governance import ApprovalRequest
from dwm_shared.utils.exceptions import NotFoundError, ValidationError, ConflictError
from dwm_shared.schemas.enums import EventType, ApprovalStatus
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import ApprovalRepository
from .workflow_resolver import WorkflowResolver
from .schemas import ApprovalRequestCreate, ApprovalDecision
from datetime import datetime

class ApprovalService:
    def __init__(self, repo: ApprovalRepository):
        self.repo = repo
        self.resolver = WorkflowResolver()

    async def create_request(self, data: ApprovalRequestCreate, actor_id: UUID) -> ApprovalRequest:
        existing = await self.repo.get_request_by_object(data.object_type, data.object_id, data.tenant_id)
        if existing and existing.status in [ApprovalStatus.PENDING, ApprovalStatus.IN_PROGRESS]:
            raise ConflictError(f"Approval request already in progress for {data.object_type} {data.object_id}")

        req = ApprovalRequest(
            tenant_id=data.tenant_id,
            object_type=data.object_type,
            object_id=data.object_id,
            requester_person_id=data.requester_person_id,
            status=ApprovalStatus.PENDING
        )
        created = await self.repo.create_request(req)
        
        # Resolve workflow steps
        steps = await self.resolver.resolve_steps(created)
        await self.repo.create_steps(steps)
        
        created.status = ApprovalStatus.IN_PROGRESS
        
        event = DomainEvent(
            event_type="APPROVAL_REQUESTED",
            tenant_id=data.tenant_id,
            producer_service="governance",
            aggregate_type="approval_request",
            aggregate_id=created.request_id,
            actor_id=actor_id,
            payload={"object_type": data.object_type, "object_id": str(data.object_id)}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "CREATE", "approval_request", created.request_id, actor_id, data.tenant_id, new_value={"status": "IN_PROGRESS"})
        return created

    async def make_decision(self, request_id: UUID, data: ApprovalDecision, tenant_id: UUID, actor_id: UUID) -> ApprovalRequest:
        req = await self.repo.get_request_by_id(request_id, tenant_id)
        if not req:
            raise NotFoundError("ApprovalRequest", str(request_id))
            
        if req.status != ApprovalStatus.IN_PROGRESS:
            raise ValidationError(f"Request is not in progress. Current status: {req.status}")
            
        pending_steps = await self.repo.get_pending_steps(request_id, tenant_id)
        if not pending_steps:
            req.status = ApprovalStatus.APPROVED
            await self.repo.update_request(req)
            return req
            
        current_step = pending_steps[0]
        # In real life, check if actor_id satisfies current_step.required_role or required_position_id here
        
        current_step.status = data.decision
        current_step.decided_by = actor_id
        current_step.decided_at = datetime.utcnow()
        current_step.comments = data.comments
        
        if data.decision in ["REJECTED", "REQUESTS_CHANGES"]:
            req.status = data.decision
        elif len(pending_steps) == 1 and data.decision == "APPROVED":
            req.status = ApprovalStatus.APPROVED
            
        await self.repo.db.flush()
        
        if req.status in [ApprovalStatus.APPROVED, "REJECTED", "REQUESTS_CHANGES"]:
            event = DomainEvent(
                event_type=f"APPROVAL_{req.status}",
                tenant_id=tenant_id,
                producer_service="governance",
                aggregate_type="approval_request",
                aggregate_id=req.request_id,
                actor_id=actor_id,
                payload={"object_type": req.object_type, "object_id": str(req.object_id)}
            )
            await publish_event(self.repo.db, event)
            
        await emit_audit(self.repo.db, "MAKE_DECISION", "approval_request", req.request_id, actor_id, tenant_id, None, {"decision": data.decision})
        return req

    async def get_approval_status(self, object_type: str, object_id: UUID, tenant_id: UUID) -> dict:
        req = await self.repo.get_request_by_object(object_type, object_id, tenant_id)
        if not req:
            return {"status": "NOT_REQUESTED"}
        return {"status": req.status, "request_id": str(req.request_id)}
