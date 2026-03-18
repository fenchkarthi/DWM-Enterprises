from uuid import UUID
from dwm_shared.models.roles import Position
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.schemas.enums import EventType
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import PositionRepository
from .schemas import PositionCreate, PositionUpdate

class PositionService:
    def __init__(self, repo: PositionRepository):
        self.repo = repo

    async def create_position(self, data: PositionCreate, tenant_id: UUID, actor_id: UUID) -> Position:
        pos = Position(
            tenant_id=tenant_id,
            code=data.code,
            name=data.name,
            scope_type=data.scope_type,
            org_unit_id=data.org_unit_id,
            reports_to_position_id=data.reports_to_position_id,
            level=data.level,
            can_own_process=data.can_own_process,
            can_review=data.can_review,
            can_approve=data.can_approve,
            can_audit=data.can_audit
        )
        created = await self.repo.create(pos)
        
        event = DomainEvent(
            event_type=EventType.POSITION_CREATED,
            tenant_id=tenant_id,
            producer_service="core",
            aggregate_type="position",
            aggregate_id=created.position_id,
            actor_id=actor_id,
            payload={"code": pos.code, "name": pos.name}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "CREATE", "position", pos.position_id, actor_id, tenant_id, new_value={"code": pos.code})
        
        return created

    async def update_position(self, position_id: UUID, data: PositionUpdate, tenant_id: UUID, actor_id: UUID) -> Position:
        pos = await self.repo.get_by_id(position_id, tenant_id)
        if not pos:
            raise NotFoundError("Position", str(position_id))
            
        old_val = {"name": pos.name}
        
        if data.name: pos.name = data.name
        if data.org_unit_id is not None: pos.org_unit_id = data.org_unit_id
        if data.reports_to_position_id is not None: pos.reports_to_position_id = data.reports_to_position_id
        if data.level is not None: pos.level = data.level
        if data.can_own_process is not None: pos.can_own_process = data.can_own_process
        if data.can_review is not None: pos.can_review = data.can_review
        if data.can_approve is not None: pos.can_approve = data.can_approve
        if data.can_audit is not None: pos.can_audit = data.can_audit
            
        updated = await self.repo.update(pos)
        await emit_audit(self.repo.db, "UPDATE", "position", pos.position_id, actor_id, tenant_id, old_val, {"name": pos.name})
        return updated
        
    async def list_positions(self, tenant_id: UUID, org_unit_id: UUID | None = None) -> list[Position]:
        return list(await self.repo.list_all(tenant_id, org_unit_id))
