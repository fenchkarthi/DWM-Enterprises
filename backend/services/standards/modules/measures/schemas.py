from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID

class MeasureBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    type: str # KPI, KRI, PI
    unit_of_measure: str
    collection_frequency: str
    better_direction: str # HIGHER, LOWER, RANGE

class MeasureCreate(MeasureBase):
    owner_position_id: UUID

class MeasureUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    unit_of_measure: Optional[str] = None
    collection_frequency: Optional[str] = None

class MeasureResponse(MeasureBase):
    measure_id: UUID
    owner_position_id: UUID
    status: str
    version_no: int
    active_flag: bool

    class Config:
        from_attributes = True

class MeasureTargetCreate(BaseModel):
    target_value: float
    red_threshold: Optional[float] = None
    amber_threshold: Optional[float] = None
    green_threshold: Optional[float] = None
