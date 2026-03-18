from uuid import UUID
from dwm_shared.models.standardization import SOP, SOPStep
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.schemas.enums import EventType, StandardStatus
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import SOPRepository
from .versioning import SOPVersioningService
from .schemas import SOPCreate, SOPUpdate

class SOPService:
    def __init__(self, repo: SOPRepository):
        self.repo = repo
        self.versioning = SOPVersioningService(repo)

    async def create_sop(self, data: SOPCreate, tenant_id: UUID, actor_id: UUID) -> SOP:
        sop = SOP(
            tenant_id=tenant_id,
            process_id=data.process_id,
            title=data.title,
            description=data.description,
            status=StandardStatus.DRAFT
        )
        created = await self.repo.create_sop(sop)
        await emit_audit(self.repo.db, "CREATE", "sop", sop.sop_id, actor_id, tenant_id, new_value={"title": sop.title})
        return created

    async def update_sop(self, sop_id: UUID, data: SOPUpdate, tenant_id: UUID, actor_id: UUID):
        sop = await self.repo.get_sop_by_id(sop_id, tenant_id)
        if not sop:
            raise NotFoundError("SOP", str(sop_id))
            
        old_val = {"title": sop.title}
        
        if data.title: sop.title = data.title
        if data.description: sop.description = data.description
        
        if data.steps is not None:
            db_steps = [
                SOPStep(
                    tenant_id=tenant_id,
                    sop_id=sop_id,
                    step_number=s.step_number,
                    title=s.title,
                    description=s.description,
                    pfc_node_id=s.pfc_node_id
                ) for s in data.steps
            ]
            await self.repo.update_steps(sop_id, tenant_id, db_steps)

        sop.version_no += 1
        await self.repo.db.flush()
        
        event = DomainEvent(
            event_type="SOP_UPDATED",
            tenant_id=tenant_id,
            producer_service="standards",
            aggregate_type="sop",
            aggregate_id=sop_id,
            actor_id=actor_id,
            payload={"action": "updated"}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "UPDATE", "sop", sop.sop_id, actor_id, tenant_id, old_val, {"title": sop.title})
        return sop
