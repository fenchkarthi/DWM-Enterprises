from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class ApprovalRequestBase(BaseModel):
    object_type: str
    object_id: UUID
    requester_person_id: UUID
    tenant_id: UUID

class ApprovalRequestCreate(ApprovalRequestBase):
    pass

class ApprovalRequestResponse(ApprovalRequestBase):
    request_id: UUID
    status: str
    requested_at: datetime
    
    class Config:
        from_attributes = True

class ApprovalDecision(BaseModel):
    decision: str # APPROVED, REJECTED, REQUESTS_CHANGES
    comments: Optional[str] = None
