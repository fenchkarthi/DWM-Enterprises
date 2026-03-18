from uuid import UUID
from dwm_shared.models.standardization import PFC, PFCNode, PFCConnector
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.schemas.enums import EventType, StandardStatus
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import PFCRepository
from .schemas import PFCCanvasUpdate
from .validator import PFCValidator

class PFCService:
    def __init__(self, repo: PFCRepository):
        self.repo = repo
        self.validator = PFCValidator()
        
    async def create_pfc(self, process_id: UUID, tenant_id: UUID, actor_id: UUID) -> PFC:
        pfc = PFC(
            tenant_id=tenant_id,
            process_id=process_id,
            status=StandardStatus.DRAFT
        )
        created = await self.repo.create_pfc(pfc)
        await emit_audit(self.repo.db, "CREATE", "pfc", pfc.pfc_id, actor_id, tenant_id, new_value={})
        return created

    async def update_canvas(self, pfc_id: UUID, data: PFCCanvasUpdate, tenant_id: UUID, actor_id: UUID):
        pfc = await self.repo.get_pfc_by_id(pfc_id, tenant_id)
        if not pfc:
            raise NotFoundError("PFC", str(pfc_id))
            
        self.validator.validate(data)
        
        db_nodes = [
            PFCNode(
                tenant_id=tenant_id,
                pfc_id=pfc_id,
                client_id=n.client_id,
                node_type=n.node_type,
                title=n.title,
                description=n.description,
                role_id=n.role_id,
                x_position=n.x_position,
                y_position=n.y_position
            ) for n in data.nodes
        ]
        
        db_connectors = [
            PFCConnector(
                tenant_id=tenant_id,
                pfc_id=pfc_id,
                client_id=c.client_id,
                source_client_id=c.source_client_id,
                target_client_id=c.target_client_id,
                label=c.label
            ) for c in data.connectors
        ]
        
        await self.repo.update_canvas(pfc_id, tenant_id, db_nodes, db_connectors)
        
        event = DomainEvent(
            event_type="PFC_UPDATED",
            tenant_id=tenant_id,
            producer_service="standards",
            aggregate_type="pfc",
            aggregate_id=pfc_id,
            actor_id=actor_id,
            payload={"action": "canvas_update"}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "UPDATE", "pfc_canvas", pfc_id, actor_id, tenant_id, None, {"node_count": len(db_nodes)})
