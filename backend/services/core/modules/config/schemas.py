from pydantic import BaseModel
from typing import Any
from uuid import UUID

class TenantConfigCreate(BaseModel):
    module: str
    config_key: str
    config_value_json: dict[str, Any]

class TenantConfigUpdate(BaseModel):
    config_value_json: dict[str, Any]

class TenantConfigResponse(BaseModel):
    config_id: UUID
    module: str
    config_key: str
    config_value_json: dict[str, Any]
    
    class Config:
        from_attributes = True

class ContextDimensionCreate(BaseModel):
    dimension_name: str
    enabled_flag: bool = True
    required_flag: bool = False
    display_order: int = 0

class ContextDimensionResponse(ContextDimensionCreate):
    id: UUID
    
    class Config:
        from_attributes = True
