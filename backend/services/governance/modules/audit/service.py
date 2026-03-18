from uuid import UUID
from dwm_shared.models.configuration import AuditEvent
from .repo import AuditRepository
from .schemas import AuditEventCreate, AuditEventQuery

class AuditService:
    def __init__(self, repo: AuditRepository):
        self.repo = repo

    async def record_event(self, data: AuditEventCreate) -> AuditEvent:
        event = AuditEvent(
            tenant_id=data.tenant_id,
            action=data.action,
            entity_type=data.entity_type,
            entity_id=data.entity_id,
            actor_id=data.actor_id,
            old_value_json=data.old_value_json,
            new_value_json=data.new_value_json
        )
        return await self.repo.create_event(event)

    async def query_events(self, query: AuditEventQuery, tenant_id: UUID) -> list[AuditEvent]:
        # Filter None values from query
        q_args = {k: v for k, v in query.model_dump().items() if v is not None}
        events = await self.repo.query_events(tenant_id, **q_args)
        return list(events)
