from pydantic import BaseModel
from typing import Optional
from uuid import UUID

class PDCACycleBase(BaseModel):
    abnormality_id: UUID
    title: str
    description: Optional[str] = None
    stage: str # PLAN, DO, CHECK, ACT

class PDCACycleCreate(PDCACycleBase):
    pass

class PDCACycleUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

class PDCACycleResponse(PDCACycleBase):
    pdca_id: UUID
    active_flag: bool
    version_no: int
    
    class Config:
        from_attributes = True
