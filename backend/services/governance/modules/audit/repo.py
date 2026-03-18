from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.configuration import AuditEvent

class AuditRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_event(self, event: AuditEvent) -> AuditEvent:
        self.db.add(event)
        await self.db.flush()
        return event

    async def query_events(self, tenant_id: UUID, **kwargs) -> Sequence[AuditEvent]:
        stmt = select(AuditEvent).where(AuditEvent.tenant_id == tenant_id)
        
        if kwargs.get('entity_type'):
            stmt = stmt.where(AuditEvent.entity_type == kwargs['entity_type'])
        if kwargs.get('entity_id'):
            stmt = stmt.where(AuditEvent.entity_id == kwargs['entity_id'])
        if kwargs.get('actor_id'):
            stmt = stmt.where(AuditEvent.actor_id == kwargs['actor_id'])
        if kwargs.get('start_time'):
            stmt = stmt.where(AuditEvent.created_at >= kwargs['start_time'])
        if kwargs.get('end_time'):
            stmt = stmt.where(AuditEvent.created_at <= kwargs['end_time'])
            
        stmt = stmt.order_by(AuditEvent.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()
