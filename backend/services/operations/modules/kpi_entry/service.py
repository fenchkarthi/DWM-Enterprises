from uuid import UUID
from dwm_shared.models.measures import MeasureEntry
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.schemas.enums import EventType, RAGStatus
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from clients.standards_client import standards_client
from .repo import KPIEntryRepository
from .schemas import KPIEntryCreate, BulkKPIEntryRequest

class KPIEntryService:
    def __init__(self, repo: KPIEntryRepository):
        self.repo = repo

    async def _calculate_rag(self, measure_id: UUID, actual_value: float, tenant_id: UUID) -> tuple[str, float, float]:
        try:
            measure_data = await standards_client.get_measure(str(measure_id), str(tenant_id))
            target_val = 100.0 # Mock fallback targeting
            variance = 0.0
            rag = RAGStatus.GREEN
            return rag, variance, target_val
        except Exception:
            return RAGStatus.GRAY, 0.0, 0.0

    async def create_entry(self, data: KPIEntryCreate, tenant_id: UUID, actor_id: UUID) -> MeasureEntry:
        rag, variance, target = await self._calculate_rag(data.measure_id, data.actual_value, tenant_id)
        
        entry = MeasureEntry(
            tenant_id=tenant_id,
            measure_id=data.measure_id,
            period_start=data.period_start,
            period_end=data.period_end,
            actual_value=data.actual_value,
            target_value=target,
            variance_pct=variance,
            rag_status=rag,
            entered_by=actor_id,
            comments=data.comments,
            evidence_url=data.evidence_url
        )
        created = await self.repo.create_entry(entry)
        
        event = DomainEvent(
            event_type="KPI_ENTRY_LOGGED",
            tenant_id=tenant_id,
            producer_service="operations",
            aggregate_type="measure_entry",
            aggregate_id=created.entry_id,
            actor_id=actor_id,
            payload={"measure_id": str(data.measure_id), "rag_status": rag}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "CREATE", "measure_entry", created.entry_id, actor_id, tenant_id, new_value={"value": data.actual_value})
        
        return created

    async def bulk_create_entries(self, data: BulkKPIEntryRequest, tenant_id: UUID, actor_id: UUID) -> list[MeasureEntry]:
        results = []
        for entry_data in data.entries:
            results.append(await self.create_entry(entry_data, tenant_id, actor_id))
        return results
