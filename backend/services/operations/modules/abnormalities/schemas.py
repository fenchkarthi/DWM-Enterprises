from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class AbnormalityBase(BaseModel):
    title: str
    description: str
    reported_by_person_id: UUID
    org_unit_id: UUID
    pfc_node_id: Optional[UUID] = None
    level: str # L0-L4

class AbnormalityCreate(AbnormalityBase):
    pass

class AbnormalityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    level: Optional[str] = None

class AbnormalityAdvanceRequest(BaseModel):
    notes: Optional[str] = None

class CorrectiveActionBase(BaseModel):
    abnormality_id: UUID
    description: str
    assigned_to_position_id: UUID
    due_date: datetime
    pdca_stage: str

class CorrectiveActionCreate(CorrectiveActionBase):
    pass

class AbnormalityResponse(AbnormalityBase):
    abnormality_id: UUID
    stage: str # Enums.AbnormalityStage
    owner_position_id: UUID
    active_flag: bool
    version_no: int
    
    class Config:
        from_attributes = True

class CorrectiveActionResponse(CorrectiveActionBase):
    action_id: UUID
    status: str
    
    class Config:
        from_attributes = True
