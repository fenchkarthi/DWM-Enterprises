from pydantic import BaseModel
from typing import Optional
from uuid import UUID

class PositionBase(BaseModel):
    code: str
    name: str
    scope_type: str
    org_unit_id: Optional[UUID] = None
    reports_to_position_id: Optional[UUID] = None
    level: Optional[int] = None
    can_own_process: bool = False
    can_review: bool = False
    can_approve: bool = False
    can_audit: bool = False

class PositionCreate(PositionBase):
    pass

class PositionUpdate(BaseModel):
    name: Optional[str] = None
    org_unit_id: Optional[UUID] = None
    reports_to_position_id: Optional[UUID] = None
    level: Optional[int] = None
    can_own_process: Optional[bool] = None
    can_review: Optional[bool] = None
    can_approve: Optional[bool] = None
    can_audit: Optional[bool] = None

class PositionResponse(PositionBase):
    position_id: UUID
    active_flag: bool
    version_no: int
    
    class Config:
        from_attributes = True
