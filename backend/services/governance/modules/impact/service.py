from uuid import UUID
from dwm_shared.models.governance import ImpactAnalysis
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import ImpactRepository
from .analyzer import ImpactAnalyzer
from .schemas import ImpactAnalysisCreate

class ImpactService:
    def __init__(self, repo: ImpactRepository):
        self.repo = repo
        self.analyzer = ImpactAnalyzer()

    async def run_impact_analysis(self, data: ImpactAnalysisCreate, tenant_id: UUID, actor_id: UUID) -> ImpactAnalysis:
        analysis = ImpactAnalysis(
            tenant_id=tenant_id,
            source_object_type=data.source_object_type,
            source_object_id=data.source_object_id,
            triggered_by_person_id=data.triggered_by_person_id,
            status="IN_PROGRESS"
        )
        created = await self.repo.create_analysis(analysis)
        
        # Run graph traversal (In real life, might be dispatched as an async celery/arq task)
        items = await self.analyzer.run_analysis(created, tenant_id)
        await self.repo.create_items(items)
        
        created.status = "COMPLETED"
        await self.repo.db.flush()
        
        event = DomainEvent(
            event_type="IMPACT_ANALYSIS_COMPLETED",
            tenant_id=tenant_id,
            producer_service="governance",
            aggregate_type="impact_analysis",
            aggregate_id=created.analysis_id,
            actor_id=actor_id,
            payload={"source_object": data.source_object_type, "items_found": len(items)}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "EXECUTE", "impact_analysis", created.analysis_id, actor_id, tenant_id, new_value={"items_found": len(items)})
        
        return created

    async def get_analysis(self, analysis_id: UUID, tenant_id: UUID) -> dict:
        analysis = await self.repo.get_analysis_by_id(analysis_id, tenant_id)
        if not analysis:
            raise NotFoundError("ImpactAnalysis", str(analysis_id))
            
        items = await self.repo.get_items(analysis_id, tenant_id)
        
        return {
            "analysis_id": analysis.analysis_id,
            "source_object_type": analysis.source_object_type,
            "source_object_id": analysis.source_object_id,
            "status": analysis.status,
            "items": [
                {
                    "impacted_object_type": i.impacted_object_type,
                    "impacted_object_id": i.impacted_object_id,
                    "impact_severity": i.impact_severity,
                    "description": i.description
                } for i in items
            ]
        }
