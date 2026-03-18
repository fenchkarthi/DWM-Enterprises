from uuid import UUID
from datetime import datetime
import json
from dwm_shared.models.organization import OrganizationUnit
from dwm_shared.utils.exceptions import NotFoundError, ActivationBlockedError
from dwm_shared.schemas.enums import EventType
from dwm_shared.events.publisher import DomainEvent, publish_event
from dwm_shared.utils.audit import emit_audit
from .repo import OrgRepository
from .schemas import OrgUnitCreate, OrgUnitUpdate, OrgTreeResponse
import redis.asyncio as redis
from config import settings

class OrgService:
    def __init__(self, repo: OrgRepository):
        self.repo = repo
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)

    async def _invalidate_cache(self, tenant_id: UUID):
        try:
            await self.redis.delete(f"org_tree:{tenant_id}")
        except Exception:
            pass # Ignore redis errors in this stub implementation

    async def create_org_unit(self, data: OrgUnitCreate, tenant_id: UUID, actor_id: UUID) -> OrganizationUnit:
        org = OrganizationUnit(
            tenant_id=tenant_id,
            code=data.code,
            name=data.name,
            type=data.type,
            parent_org_unit_id=data.parent_org_unit_id,
            effective_from=data.effective_from,
            effective_to=data.effective_to
        )
        created = await self.repo.create(org)
        
        # Publish event
        event = DomainEvent(
            event_type=EventType.ORG_UNIT_CREATED,
            tenant_id=tenant_id,
            producer_service="core",
            aggregate_type="organization_unit",
            aggregate_id=created.org_unit_id,
            actor_id=actor_id,
            payload={"code": org.code, "name": org.name, "type": org.type}
        )
        await publish_event(self.repo.db, event)
        
        # Emit audit
        await emit_audit(
            db=self.repo.db,
            event_type="CREATE",
            aggregate_type="organization_unit",
            aggregate_id=org.org_unit_id,
            actor_id=actor_id,
            tenant_id=tenant_id,
            new_value={"code": org.code, "name": org.name, "type": org.type}
        )
        
        await self._invalidate_cache(tenant_id)
        return created

    async def update_org_unit(self, org_id: UUID, data: OrgUnitUpdate, tenant_id: UUID, actor_id: UUID) -> OrganizationUnit:
        org = await self.repo.get_by_id(org_id, tenant_id)
        if not org:
            raise NotFoundError("OrganizationUnit", str(org_id))
            
        old_val = {"name": org.name, "type": org.type, "parent": str(org.parent_org_unit_id)}
        
        if data.name:
            org.name = data.name
        if data.type:
            org.type = data.type
        if data.parent_org_unit_id is not None:
            org.parent_org_unit_id = data.parent_org_unit_id
            
        updated = await self.repo.update(org)
        
        # Publish Event
        event = DomainEvent(
            event_type=EventType.ORG_UNIT_UPDATED,
            tenant_id=tenant_id,
            producer_service="core",
            aggregate_type="organization_unit",
            aggregate_id=updated.org_unit_id,
            actor_id=actor_id,
            payload={"name": org.name}
        )
        await publish_event(self.repo.db, event)
        
        await emit_audit(self.repo.db, "UPDATE", "organization_unit", org.org_unit_id, actor_id, tenant_id, old_val, {"name": org.name})
        await self._invalidate_cache(tenant_id)
        return updated
        
    async def deactivate_org_unit(self, org_id: UUID, tenant_id: UUID, actor_id: UUID) -> OrganizationUnit:
        org = await self.repo.get_by_id(org_id, tenant_id)
        if not org:
            raise NotFoundError("OrganizationUnit", str(org_id))
            
        # Simplified impact check
        all_orgs = await self.repo.list_all(tenant_id)
        children = [o for o in all_orgs if o.parent_org_unit_id == org_id]
        if children:
            raise ActivationBlockedError(len(children)) # Blocking impact
            
        org.active_flag = False
        org.effective_to = datetime.utcnow().date()
        updated = await self.repo.update(org)
        
        # Publish Event
        event = DomainEvent(
            event_type=EventType.ORG_UNIT_DEACTIVATED,
            tenant_id=tenant_id,
            producer_service="core",
            aggregate_type="organization_unit",
            aggregate_id=updated.org_unit_id,
            actor_id=actor_id,
            payload={"code": org.code}
        )
        await publish_event(self.repo.db, event)
        await emit_audit(self.repo.db, "DEACTIVATE", "organization_unit", org.org_unit_id, actor_id, tenant_id, None, {"active": False})
        await self._invalidate_cache(tenant_id)
        return updated

    async def get_org_tree(self, tenant_id: UUID) -> list[dict]:
        cache_key = f"org_tree:{tenant_id}"
        try:
            cached = await self.redis.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception:
            pass
            
        all_orgs = await self.repo.list_all(tenant_id)
        
        # Build tree
        org_dict = {o.org_unit_id: {
            "org_unit_id": str(o.org_unit_id),
            "code": o.code,
            "name": o.name,
            "type": o.type,
            "parent_org_unit_id": str(o.parent_org_unit_id) if o.parent_org_unit_id else None,
            "active_flag": o.active_flag,
            "version_no": o.version_no,
            "children": []
        } for o in all_orgs}
        
        tree = []
        for org in org_dict.values():
            if org["parent_org_unit_id"] and UUID(org["parent_org_unit_id"]) in org_dict:
                org_dict[UUID(org["parent_org_unit_id"])]["children"].append(org)
            else:
                tree.append(org)
                
        try:
            await self.redis.set(cache_key, json.dumps(tree), ex=3600)
        except Exception:
            pass
        return tree
