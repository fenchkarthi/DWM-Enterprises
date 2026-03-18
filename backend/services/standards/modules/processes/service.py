from uuid import UUID
from dwm_shared.models.processes import Process
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.schemas.enums import EventType, StandardStatus
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import ProcessRepository
from .schemas import ProcessCreate, ProcessUpdate

class ProcessService:
    def __init__(self, repo: ProcessRepository):
        self.repo = repo

    async def create_process(self, data: ProcessCreate, tenant_id: UUID, actor_id: UUID) -> Process:
        proc = Process(
            tenant_id=tenant_id,
            code=data.code,
            name=data.name,
            description=data.description,
            level=data.level,
            parent_process_id=data.parent_process_id,
            owner_position_id=data.owner_position_id,
            purpose=data.purpose,
            scope=data.scope,
            status=StandardStatus.DRAFT,
            effective_from=data.effective_from,
            effective_to=data.effective_to
        )
        created = await self.repo.create(proc)
        
        event = DomainEvent(
            event_type="PROCESS_CREATED",
            tenant_id=tenant_id,
            producer_service="standards",
            aggregate_type="process",
            aggregate_id=created.process_id,
            actor_id=actor_id,
            payload={"code": proc.code, "name": proc.name}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "CREATE", "process", proc.process_id, actor_id, tenant_id, new_value={"code": proc.code})
        
        return created

    async def update_process(self, process_id: UUID, data: ProcessUpdate, tenant_id: UUID, actor_id: UUID) -> Process:
        proc = await self.repo.get_by_id(process_id, tenant_id)
        if not proc:
            raise NotFoundError("Process", str(process_id))
            
        old_val = {"name": proc.name}
        
        if data.name: proc.name = data.name
        if data.description: proc.description = data.description
        if data.purpose: proc.purpose = data.purpose
        if data.scope: proc.scope = data.scope
        if data.effective_to: proc.effective_to = data.effective_to
            
        updated = await self.repo.update(proc)
        await emit_audit(self.repo.db, "UPDATE", "process", proc.process_id, actor_id, tenant_id, old_val, {"name": proc.name})
        return updated
