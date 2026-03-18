from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date
from uuid import UUID

class PersonBase(BaseModel):
    employee_code: str
    full_name: str
    email: EmailStr
    employment_type: str
    home_org_unit_id: Optional[UUID] = None
    joined_on: Optional[date] = None

class PersonCreate(PersonBase):
    pass

class PersonUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    employment_type: Optional[str] = None
    home_org_unit_id: Optional[UUID] = None
    status: Optional[str] = None
    separated_on: Optional[date] = None
class PersonRead(PersonBase):
    id: UUID
    status: str
    tenant_id: UUID

    class Config:
        from_attributes = True
