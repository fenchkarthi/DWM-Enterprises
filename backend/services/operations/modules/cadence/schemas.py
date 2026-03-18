from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class MeetingActionBase(BaseModel):
    description: str
    assigned_to_position_id: UUID
    due_date: datetime

class CadenceMeetingBase(BaseModel):
    org_unit_id: UUID
    meeting_type: str
    scheduled_start: datetime
    scheduled_end: datetime

class CadenceMeetingCreate(CadenceMeetingBase):
    pass

class CadenceMeetingUpdate(BaseModel):
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    status: Optional[str] = None
    minutes_notes: Optional[str] = None

class MeetingActionCreate(MeetingActionBase):
    pass

class MeetingActionResponse(MeetingActionBase):
    action_id: UUID
    meeting_id: UUID
    status: str
    
    class Config:
        from_attributes = True

class CadenceMeetingResponse(CadenceMeetingBase):
    meeting_id: UUID
    status: str
    actual_start: Optional[datetime]
    actual_end: Optional[datetime]
    
    class Config:
        from_attributes = True
