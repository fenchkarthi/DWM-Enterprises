from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import AuditEventCreate, AuditEventResponse, AuditEventQuery
from .repo import AuditRepository
from .service import AuditService

router = APIRouter()

def get_audit_service(db: AsyncSession = Depends(get_db)) -> AuditService:
    return AuditService(AuditRepository(db))

@router.post("/", response_model=ApiResponse[AuditEventResponse])
async def record_audit_event(
    data: AuditEventCreate,
    service: AuditService = Depends(get_audit_service)
    # Note: normally service-to-service auth bypasses strict user-context
):
    event = await service.record_event(data)
    await service.repo.db.commit()
    return ApiResponse.ok(event)

@router.post("/query", response_model=ApiResponse[list[AuditEventResponse]])
async def query_audit_events(
    query: AuditEventQuery,
    user: UserContext = Depends(require_permission("gov:read")), # Must be admin/auditor
    service: AuditService = Depends(get_audit_service)
):
    events = await service.query_events(query, user.tenant_id)
    return ApiResponse.ok(events)
