from pydantic import BaseModel
from typing import Optional, Any
from uuid import UUID
from datetime import date

class RoleSheetBase(BaseModel):
    level: str
    parent_role_sheet_id: Optional[UUID] = None
    position_id: Optional[UUID] = None
    org_unit_id: Optional[UUID] = None
    purpose: Optional[str] = None
    authority_matrix_json: dict = {}
    competency_requirements_json: list = []
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None

class RoleSheetCreate(RoleSheetBase):
    pass

class EffectiveRoleProfile(BaseModel):
    position_id: UUID
    merged_purpose: str
    merged_responsibilities: list[dict]
    inherited_role_sheets: list[UUID]
