from uuid import UUID
from dwm_shared.models.governance import RevisionRequest
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import RevisionRepository
from .schemas import RevisionRequestCreate, RevisionRequestUpdate

class RevisionService:
    def __init__(self, repo: RevisionRepository):
        self.repo = repo

    async def create_request(self, data: RevisionRequestCreate, tenant_id: UUID, actor_id: UUID) -> RevisionRequest:
        req = RevisionRequest(
            tenant_id=tenant_id,
            object_type=data.object_type,
            object_id=data.object_id,
            requester_person_id=data.requester_person_id,
            reason=data.reason,
            status="OPEN"
        )
        created = await self.repo.create_request(req)
        
        event = DomainEvent(
            event_type="REVISION_REQUESTED",
            tenant_id=tenant_id,
            producer_service="governance",
            aggregate_type="revision_request",
            aggregate_id=created.revision_id,
            actor_id=actor_id,
            payload={"object_type": data.object_type, "object_id": str(data.object_id)}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "CREATE", "revision_request", created.revision_id, actor_id, tenant_id, new_value={"reason": data.reason})
        return created

    async def close_request(self, revision_id: UUID, data: RevisionRequestUpdate, tenant_id: UUID, actor_id: UUID) -> RevisionRequest:
        req = await self.repo.get_request_by_id(revision_id, tenant_id)
        if not req:
            raise NotFoundError("RevisionRequest", str(revision_id))
            
        old_status = req.status
        req.status = data.status
        updated = await self.repo.update_request(req)
        
        event = DomainEvent(
            event_type="REVISION_CLOSED",
            tenant_id=tenant_id,
            producer_service="governance",
            aggregate_type="revision_request",
            aggregate_id=updated.revision_id,
            actor_id=actor_id,
            payload={"status": data.status}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "UPDATE", "revision_request", updated.revision_id, actor_id, tenant_id, {"status": old_status}, {"status": data.status})
        return updated
