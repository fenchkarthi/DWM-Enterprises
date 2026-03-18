from uuid import UUID
from datetime import datetime
from dwm_shared.models.operations import CadenceMeeting, MeetingAction, MeetingSignoff
from dwm_shared.utils.exceptions import NotFoundError, ValidationError
from dwm_shared.schemas.enums import EventType
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import CadenceRepository
from .schemas import CadenceMeetingCreate, CadenceMeetingUpdate, MeetingActionCreate

class CadenceService:
    def __init__(self, repo: CadenceRepository):
        self.repo = repo

    async def create_meeting(self, data: CadenceMeetingCreate, tenant_id: UUID, actor_id: UUID) -> CadenceMeeting:
        meeting = CadenceMeeting(
            tenant_id=tenant_id,
            org_unit_id=data.org_unit_id,
            meeting_type=data.meeting_type,
            scheduled_start=data.scheduled_start,
            scheduled_end=data.scheduled_end,
            status="SCHEDULED"
        )
        created = await self.repo.create_meeting(meeting)
        await emit_audit(self.repo.db, "CREATE", "cadence_meeting", meeting.meeting_id, actor_id, tenant_id, new_value={"type": meeting.meeting_type})
        return created

    async def update_meeting(self, meeting_id: UUID, data: CadenceMeetingUpdate, tenant_id: UUID, actor_id: UUID) -> CadenceMeeting:
        meeting = await self.repo.get_meeting_by_id(meeting_id, tenant_id)
        if not meeting:
            raise NotFoundError("CadenceMeeting", str(meeting_id))
            
        old_val = {"status": meeting.status}
        
        if data.status: meeting.status = data.status
        if data.actual_start: meeting.actual_start = data.actual_start
        if data.actual_end: meeting.actual_end = data.actual_end
        if data.minutes_notes: meeting.minutes_notes = data.minutes_notes
        
        updated = await self.repo.update_meeting(meeting)
        await emit_audit(self.repo.db, "UPDATE", "cadence_meeting", meeting.meeting_id, actor_id, tenant_id, old_val, {"status": meeting.status})
        
        if data.status == "COMPLETED":
            event = DomainEvent(
                event_type="MEETING_COMPLETED",
                tenant_id=tenant_id,
                producer_service="operations",
                aggregate_type="cadence_meeting",
                aggregate_id=meeting.meeting_id,
                actor_id=actor_id,
                payload={"type": meeting.meeting_type}
            )
            await publish_event(self.repo.db, event)
            
        return updated

    async def add_action(self, meeting_id: UUID, data: MeetingActionCreate, tenant_id: UUID, actor_id: UUID) -> MeetingAction:
        meeting = await self.repo.get_meeting_by_id(meeting_id, tenant_id)
        if not meeting:
            raise NotFoundError("CadenceMeeting", str(meeting_id))
            
        action = MeetingAction(
            tenant_id=tenant_id,
            meeting_id=meeting_id,
            description=data.description,
            assigned_to_position_id=data.assigned_to_position_id,
            due_date=data.due_date,
            status="OPEN"
        )
        return await self.repo.create_action(action)
