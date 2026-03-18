from uuid import UUID
from datetime import datetime
from dwm_shared.models.assignments import Assignment
from dwm_shared.utils.audit import emit_audit
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.schemas.enums import EventType
from .repo import AssignmentRepository
from .ownership_resolver import OwnershipResolver
from .schemas import AssignmentCreate

class AssignmentService:
    def __init__(self, repo: AssignmentRepository):
        self.repo = repo
        self.resolver = OwnershipResolver(repo)

    async def create_assignment(self, data: AssignmentCreate, tenant_id: UUID, actor_id: UUID) -> Assignment:
        assignment = Assignment(
            tenant_id=tenant_id,
            person_id=data.person_id,
            position_id=data.position_id,
            assignment_type=data.assignment_type,
            primary_flag=data.primary_flag,
            effective_from=data.effective_from,
            effective_to=data.effective_to
        )
        created = await self.repo.create(assignment, data.dimensions)
        await emit_audit(self.repo.db, "CREATE", "assignment", created.assignment_id, actor_id, tenant_id, new_value=data.model_dump(mode='json'))
        
        event = DomainEvent(
            event_type=EventType.ASSIGNMENT_ACTIVATED,
            tenant_id=tenant_id,
            producer_service="core",
            aggregate_type="assignment",
            aggregate_id=created.assignment_id,
            actor_id=actor_id,
            payload={"person_id": str(created.person_id), "position_id": str(created.position_id)}
        )
        await publish_event(self.repo.db, event)
        
        return created

    async def get_effective_owner(self, position_id: UUID, context: dict, tenant_id: UUID) -> UUID:
        return await self.resolver.resolve_effective_owner(position_id, context, tenant_id)
