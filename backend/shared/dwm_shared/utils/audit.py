from uuid import UUID
from typing import Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

logger = structlog.get_logger()

async def emit_audit(
    db: AsyncSession,
    event_type: str,
    aggregate_type: str,
    aggregate_id: UUID,
    actor_id: Optional[UUID],
    tenant_id: UUID,
    old_value: Optional[dict[str, Any]] = None,
    new_value: Optional[dict[str, Any]] = None,
    correlation_id: Optional[UUID] = None
) -> None:
    """Emits an audit event. Usually called as a background task after transaction commit."""
    from dwm_shared.models.configuration import AuditEvent
    
    try:
        audit_event = AuditEvent(
            tenant_id=tenant_id,
            event_type=event_type,
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            actor_id=actor_id,
            correlation_id=correlation_id,
            payload_json={
                "old": old_value,
                "new": new_value
            }
        )
        db.add(audit_event)
        await db.commit()
    except Exception as e:
        logger.error("audit_emission_failed", error=str(e), exc_info=True)
        await db.rollback()
