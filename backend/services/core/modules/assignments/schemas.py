from pydantic import BaseModel
from typing import Optional
from datetime import date
from uuid import UUID

class AssignmentBase(BaseModel):
    person_id: UUID
    position_id: UUID
    assignment_type: str
    primary_flag: bool = False
    effective_from: date
    effective_to: Optional[date] = None

class AssignmentCreate(AssignmentBase):
    dimensions: dict[str, str] = {}

class OwnershipResolutionRequest(BaseModel):
    position_id: UUID
    context: dict[str, str] = {}
