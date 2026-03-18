from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID

class SOPStepBase(BaseModel):
    step_number: int
    title: str
    description: str
    pfc_node_id: Optional[UUID] = None

class SOPBase(BaseModel):
    process_id: UUID
    title: str
    description: Optional[str] = None

class SOPCreate(SOPBase):
    pass

class SOPUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    steps: Optional[List[SOPStepBase]] = None

class SOPResponse(SOPBase):
    sop_id: UUID
    version_no: int
    status: str
    active_flag: bool
    
    class Config:
        from_attributes = True

class StandardVersionBase(BaseModel):
    version_no: int
    change_summary: str
    published_by: Optional[UUID] = None
