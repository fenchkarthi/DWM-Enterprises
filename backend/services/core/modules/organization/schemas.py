from pydantic import BaseModel
from typing import Optional
from datetime import date
from uuid import UUID

class OrgUnitBase(BaseModel):
    code: str
    name: str
    type: str
    parent_org_unit_id: Optional[UUID] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None

class OrgUnitCreate(OrgUnitBase):
    pass

class OrgUnitUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    parent_org_unit_id: Optional[UUID] = None
    effective_to: Optional[date] = None

class OrgUnitResponse(OrgUnitBase):
    org_unit_id: UUID
    active_flag: bool
    version_no: int
    
    class Config:
        from_attributes = True

class OrgTreeResponse(OrgUnitResponse):
    children: list["OrgTreeResponse"] = []
    
    class Config:
        from_attributes = True
