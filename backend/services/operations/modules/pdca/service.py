from uuid import UUID
from dwm_shared.models.operations import PDCACycle
from dwm_shared.utils.exceptions import NotFoundError, ValidationError
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import PDCARepository
from .schemas import PDCACycleCreate, PDCACycleUpdate

class PDCAService:
    def __init__(self, repo: PDCARepository):
        self.repo = repo

    async def create_cycle(self, data: PDCACycleCreate, tenant_id: UUID, actor_id: UUID) -> PDCACycle:
        cycle = PDCACycle(
            tenant_id=tenant_id,
            abnormality_id=data.abnormality_id,
            title=data.title,
            description=data.description,
            stage=data.stage
        )
        created = await self.repo.create_cycle(cycle)
        
        event = DomainEvent(
            event_type="PDCA_CREATED",
            tenant_id=tenant_id,
            producer_service="operations",
            aggregate_type="pdca_cycle",
            aggregate_id=created.pdca_id,
            actor_id=actor_id,
            payload={"abnormality_id": str(created.abnormality_id)}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "CREATE", "pdca_cycle", created.pdca_id, actor_id, tenant_id, new_value={"title": data.title})
        return created

    async def advance_stage(self, pdca_id: UUID, target_stage: str, tenant_id: UUID, actor_id: UUID) -> PDCACycle:
        cycle = await self.repo.get_cycle_by_id(pdca_id, tenant_id)
        if not cycle:
            raise NotFoundError("PDCACycle", str(pdca_id))
            
        valid_stages = ["PLAN", "DO", "CHECK", "ACT", "CLOSED"]
        try:
            curr_idx = valid_stages.index(cycle.stage)
            tgt_idx = valid_stages.index(target_stage)
            if tgt_idx != curr_idx + 1:
                raise ValueError()
        except ValueError:
            raise ValidationError(f"Invalid PDCA transition from {cycle.stage} to {target_stage}")

        old_stage = cycle.stage
        cycle.stage = target_stage
        updated = await self.repo.update_cycle(cycle)
        
        event = DomainEvent(
            event_type="PDCA_STAGE_CHANGED",
            tenant_id=tenant_id,
            producer_service="operations",
            aggregate_type="pdca_cycle",
            aggregate_id=updated.pdca_id,
            actor_id=actor_id,
            payload={"old_stage": old_stage, "new_stage": target_stage}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "ADVANCE", "pdca_cycle", updated.pdca_id, actor_id, tenant_id, {"stage": old_stage}, {"stage": target_stage})
        return updated
