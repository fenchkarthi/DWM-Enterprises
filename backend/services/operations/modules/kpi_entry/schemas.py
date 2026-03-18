from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import date

class KPIEntryBase(BaseModel):
    measure_id: UUID
    period_start: date
    period_end: date
    actual_value: float
    comments: Optional[str] = None
    evidence_url: Optional[str] = None

class KPIEntryCreate(KPIEntryBase):
    pass

class KPIEntryUpdate(BaseModel):
    actual_value: Optional[float] = None
    comments: Optional[str] = None
    evidence_url: Optional[str] = None

class KPIEntryResponse(KPIEntryBase):
    entry_id: UUID
    target_value: Optional[float]
    variance_pct: Optional[float]
    rag_status: str
    entered_by: UUID
    
    class Config:
        from_attributes = True

class BulkKPIEntryRequest(BaseModel):
    entries: List[KPIEntryCreate]
