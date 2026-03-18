from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import date

class ProcessBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    level: str
    parent_process_id: Optional[UUID] = None
    owner_position_id: UUID
    purpose: Optional[str] = None
    scope: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None

class ProcessCreate(ProcessBase):
    pass

class ProcessUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    purpose: Optional[str] = None
    scope: Optional[str] = None
    effective_to: Optional[date] = None

class ProcessResponse(ProcessBase):
    process_id: UUID
    active_flag: bool
    version_no: int
    status: str
    
    class Config:
        from_attributes = True
