from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID

class ImpactAnalysisItemBase(BaseModel):
    impacted_object_type: str
    impacted_object_id: UUID
    impact_severity: str # LOW, MEDIUM, HIGH, CRITICAL
    description: str

class ImpactAnalysisBase(BaseModel):
    source_object_type: str
    source_object_id: UUID
    triggered_by_person_id: UUID

class ImpactAnalysisCreate(ImpactAnalysisBase):
    pass

class ImpactAnalysisResponse(ImpactAnalysisBase):
    analysis_id: UUID
    status: str
    items: List[ImpactAnalysisItemBase] = []
    
    class Config:
        from_attributes = True
