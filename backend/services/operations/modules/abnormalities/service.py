from uuid import UUID
from dwm_shared.models.operations import Abnormality
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.schemas.enums import EventType, AbnormalityStage
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from clients.core_client import core_client
from clients.ai_client import ai_client
from .repo import AbnormalityRepository
from .schemas import AbnormalityCreate, AbnormalityUpdate
from .stage_validator import AbnormalityStageValidator

class AbnormalityService:
    def __init__(self, repo: AbnormalityRepository):
        self.repo = repo
        self.validator = AbnormalityStageValidator()

    async def create_abnormality(self, data: AbnormalityCreate, tenant_id: UUID, actor_id: UUID) -> Abnormality:
        # Resolve owner based on org_unit_id using Core service
        context = {"org_unit_id": str(data.org_unit_id)}
        try:
            owner_person_id = await core_client.resolve_owner(str(UUID(int=0)), context, str(tenant_id))
        except Exception:
            owner_person_id = str(actor_id) # Fallback to creator

        # AI analysis to augment abnormality
        ai_analysis = await ai_client.analyze_abnormality(data.description, str(tenant_id))
        notes = f"AI Suggestions: {ai_analysis.get('suggested_actions', [])}"

        abnormality = Abnormality(
            tenant_id=tenant_id,
            title=data.title,
            description=data.description,
            reported_by_person_id=data.reported_by_person_id,
            org_unit_id=data.org_unit_id,
            pfc_node_id=data.pfc_node_id,
            level=data.level,
            stage=AbnormalityStage.REPORTED,
            owner_position_id=UUID(owner_person_id) # Should be position, but using person ID in this simplified flow
        )
        created = await self.repo.create_abnormality(abnormality)
        
        event = DomainEvent(
            event_type="ABNORMALITY_REPORTED",
            tenant_id=tenant_id,
            producer_service="operations",
            aggregate_type="abnormality",
            aggregate_id=created.abnormality_id,
            actor_id=actor_id,
            payload={"level": created.level, "ai_score": ai_analysis.get('severity_score')}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "CREATE", "abnormality", created.abnormality_id, actor_id, tenant_id, new_value={"title": data.title})
        return created

    async def advance_stage(self, abnormality_id: UUID, target_stage: str, tenant_id: UUID, actor_id: UUID) -> Abnormality:
        abnormality = await self.repo.get_abnormality_by_id(abnormality_id, tenant_id)
        if not abnormality:
            raise NotFoundError("Abnormality", str(abnormality_id))
            
        actions = await self.repo.get_corrective_actions(abnormality_id, tenant_id)

        # Algorithm 8.5 validation
        self.validator.validate_transition(abnormality.stage, target_stage, actions)
        
        old_stage = abnormality.stage
        abnormality.stage = target_stage
        updated = await self.repo.update_abnormality(abnormality)
        
        event = DomainEvent(
            event_type="ABNORMALITY_STAGE_CHANGED",
            tenant_id=tenant_id,
            producer_service="operations",
            aggregate_type="abnormality",
            aggregate_id=updated.abnormality_id,
            actor_id=actor_id,
            payload={"old_stage": old_stage, "new_stage": target_stage}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "ADVANCE", "abnormality", updated.abnormality_id, actor_id, tenant_id, {"stage": old_stage}, {"stage": target_stage})
        return updated
