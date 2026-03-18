from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class NotificationCreate(BaseModel):
    user_id: UUID
    title: str
    message: str
    link_url: Optional[str] = None

class NotificationResponse(BaseModel):
    notification_id: UUID
    title: str
    message: str
    link_url: Optional[str] = None
    read_flag: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
