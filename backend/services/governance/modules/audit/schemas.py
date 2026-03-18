from pydantic import BaseModel
from typing import Optional, Any
from uuid import UUID
from datetime import datetime

class AuditEventBase(BaseModel):
    action: str
    entity_type: str
    entity_id: UUID
    actor_id: UUID
    tenant_id: UUID
    old_value_json: Optional[dict[str, Any]] = None
    new_value_json: Optional[dict[str, Any]] = None

class AuditEventCreate(AuditEventBase):
    pass

class AuditEventResponse(AuditEventBase):
    event_id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True

class AuditEventQuery(BaseModel):
    entity_type: Optional[str] = None
    entity_id: Optional[UUID] = None
    actor_id: Optional[UUID] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
