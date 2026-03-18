from pydantic import BaseModel
from typing import Optional, List, Literal
from uuid import UUID

class PFCNodeBase(BaseModel):
    client_id: str
    node_type: str
    title: str
    description: Optional[str] = None
    role_id: Optional[UUID] = None
    x_position: float = 0.0
    y_position: float = 0.0

class PFCConnectorBase(BaseModel):
    client_id: str
    source_client_id: str
    target_client_id: str
    label: Optional[str] = None

class PFCCanvasUpdate(BaseModel):
    nodes: List[PFCNodeBase]
    connectors: List[PFCConnectorBase]
