from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class RevisionRequestBase(BaseModel):
    object_type: str
    object_id: UUID
    requester_person_id: UUID
    reason: str

class RevisionRequestCreate(RevisionRequestBase):
    pass

class RevisionRequestUpdate(BaseModel):
    status: str

class RevisionRequestResponse(RevisionRequestBase):
    revision_id: UUID
    status: str
    requested_at: datetime
    
    class Config:
        from_attributes = True
