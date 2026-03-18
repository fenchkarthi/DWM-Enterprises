from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field

T = TypeVar("T")

class ErrorDetail(BaseModel):
    code: str
    message: str
    field: Optional[str] = None
    severity: str = "ERROR" # BLOCKING/ERROR/WARNING

class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)

class RequestMeta(BaseModel):
    request_id: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())

class PaginatedData(BaseModel, Generic[T]):
    items: list[T]
    page: int
    page_size: int
    total: int
    total_pages: int

class ApiResponse(BaseModel, Generic[T]):
    success: bool
    data: Optional[T] = None
    errors: Optional[list[ErrorDetail]] = None
    meta: Optional[RequestMeta] = None

    @classmethod
    def ok(cls, data: T, request_id: Optional[str] = None) -> "ApiResponse[T]":
        meta = RequestMeta(request_id=request_id) if request_id else None
        return cls(success=True, data=data, meta=meta)

    @classmethod
    def fail(cls, errors: list[ErrorDetail], request_id: Optional[str] = None) -> "ApiResponse[T]":
        meta = RequestMeta(request_id=request_id) if request_id else None
        return cls(success=False, errors=errors, meta=meta)
