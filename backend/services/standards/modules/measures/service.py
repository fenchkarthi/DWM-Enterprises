from uuid import UUID
from dwm_shared.models.measures import Measure
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.schemas.enums import EventType, StandardStatus
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import MeasureRepository
from .schemas import MeasureCreate, MeasureUpdate

class MeasureService:
    def __init__(self, repo: MeasureRepository):
        self.repo = repo

    async def create_measure(self, data: MeasureCreate, tenant_id: UUID, actor_id: UUID) -> Measure:
        measure = Measure(
            tenant_id=tenant_id,
            code=data.code,
            name=data.name,
            description=data.description,
            type=data.type,
            unit_of_measure=data.unit_of_measure,
            collection_frequency=data.collection_frequency,
            better_direction=data.better_direction,
            owner_position_id=data.owner_position_id,
            status=StandardStatus.DRAFT
        )
        created = await self.repo.create_measure(measure)
        await emit_audit(self.repo.db, "CREATE", "measure", measure.measure_id, actor_id, tenant_id, new_value={"code": measure.code})
        return created

    async def update_measure(self, measure_id: UUID, data: MeasureUpdate, tenant_id: UUID, actor_id: UUID) -> Measure:
        measure = await self.repo.get_measure_by_id(measure_id, tenant_id)
        if not measure:
            raise NotFoundError("Measure", str(measure_id))

        old_val = {"name": measure.name}

        if data.name: measure.name = data.name
        if data.description: measure.description = data.description
        if data.unit_of_measure: measure.unit_of_measure = data.unit_of_measure
        if data.collection_frequency: measure.collection_frequency = data.collection_frequency

        updated = await self.repo.update_measure(measure)
        await emit_audit(self.repo.db, "UPDATE", "measure", measure.measure_id, actor_id, tenant_id, old_val, {"name": measure.name})

        event = DomainEvent(
            event_type="MEASURE_UPDATED",
            tenant_id=tenant_id,
            producer_service="standards",
            aggregate_type="measure",
            aggregate_id=measure.measure_id,
            actor_id=actor_id,
            payload={"action": "updated"}
        )
        await publish_event(self.repo.db, event)

        return updated
