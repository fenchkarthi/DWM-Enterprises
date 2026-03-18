import json
from uuid import UUID
from dataclasses import dataclass
from typing import Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.schemas.enums import EventType

@dataclass
class DomainEvent:
    event_type: EventType
    tenant_id: UUID
    producer_service: str
    aggregate_type: str
    aggregate_id: UUID
    payload: dict[str, Any]
    actor_id: Optional[UUID] = None

async def publish_event(db: AsyncSession, event: DomainEvent) -> None:
    """Writes a domain event to the outbox table within the current transaction."""
    from dwm_shared.models.configuration import DomainEventOutbox
    
    outbox_entry = DomainEventOutbox(
        tenant_id=event.tenant_id,
        event_type=event.event_type.value,
        payload={
            "producer_service": event.producer_service,
            "aggregate_type": event.aggregate_type,
            "aggregate_id": str(event.aggregate_id),
            "actor_id": str(event.actor_id) if event.actor_id else None,
            "data": event.payload
        },
        status="PENDING"
    )
    db.add(outbox_entry)
    # Flushed immediately so it's part of the transaction
    await db.flush()
