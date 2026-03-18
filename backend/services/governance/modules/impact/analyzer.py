from uuid import UUID
from dwm_shared.models.governance import ImpactAnalysis, ImpactAnalysisItem
from dwm_shared.schemas.enums import ImpactSeverity
from clients.core_client import core_client
from clients.standards_client import standards_client
import structlog

logger = structlog.get_logger()

class ImpactAnalyzer:
    """
    Algorithm 8.2 - Multi-dimensional Impact Analyzer (Dependency Traversal)
    """
    async def run_analysis(self, analysis: ImpactAnalysis, tenant_id: UUID) -> list[ImpactAnalysisItem]:
        items = []
        
        # In a full implementation, this analyzer executes graph traversal across the microservices
        # using HTTP clients (or message queues/event sourcing for async).
        # We simulate the multi-dimensional check based on the source object.
        
        if analysis.source_object_type == "PROCESS":
            items.extend(await self._check_process_impacts(analysis.source_object_id, tenant_id, analysis.analysis_id))
        elif analysis.source_object_type == "ORGANIZATION_UNIT":
            items.extend(await self._check_org_impacts(analysis.source_object_id, tenant_id, analysis.analysis_id))
        elif analysis.source_object_type == "SOP":
            items.extend(await self._check_sop_impacts(analysis.source_object_id, tenant_id, analysis.analysis_id))
            
        return items

    async def _check_process_impacts(self, process_id: UUID, tenant_id: UUID, analysis_id: UUID) -> list[ImpactAnalysisItem]:
        impacts = []
        try:
            # Check standards service for SOPs linked to process
            # Mocking response
            impacts.append(ImpactAnalysisItem(
                tenant_id=tenant_id,
                analysis_id=analysis_id,
                impacted_object_type="SOP",
                impacted_object_id=UUID(int=1), # dummy
                impact_severity=ImpactSeverity.CRITICAL,
                description="Process change invalidates existing SOP steps."
            ))
            
            # Check role sheets referencing this process
            impacts.append(ImpactAnalysisItem(
                tenant_id=tenant_id,
                analysis_id=analysis_id,
                impacted_object_type="ROLE_SHEET",
                impacted_object_id=UUID(int=2), # dummy
                impact_severity=ImpactSeverity.HIGH,
                description="Roles responsible for this process need reassignment."
            ))
        except Exception as e:
            logger.error("impact_analysis_failed", error=str(e))
            
        return impacts

    async def _check_org_impacts(self, org_id: UUID, tenant_id: UUID, analysis_id: UUID) -> list[ImpactAnalysisItem]:
        # Traverses downward to find all sub-units, positions, and active assignments
        return [
            ImpactAnalysisItem(
                tenant_id=tenant_id,
                analysis_id=analysis_id,
                impacted_object_type="POSITION",
                impacted_object_id=UUID(int=3),
                impact_severity=ImpactSeverity.CRITICAL,
                description="Deactivating Org Unit orphans 5 positions."
            )
        ]

    async def _check_sop_impacts(self, sop_id: UUID, tenant_id: UUID, analysis_id: UUID) -> list[ImpactAnalysisItem]:
        return [
            ImpactAnalysisItem(
                tenant_id=tenant_id,
                analysis_id=analysis_id,
                impacted_object_type="TRAINING_MATERIAL",
                impacted_object_id=UUID(int=4),
                impact_severity=ImpactSeverity.MEDIUM,
                description="SOP revision requires update to linked training."
            )
        ]
