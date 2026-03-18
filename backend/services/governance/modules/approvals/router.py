from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import ApprovalRequestCreate, ApprovalRequestResponse, ApprovalDecision
from .repo import ApprovalRepository
from .service import ApprovalService

router = APIRouter()

def get_approval_service(db: AsyncSession = Depends(get_db)) -> ApprovalService:
    return ApprovalService(ApprovalRepository(db))

@router.post("/", response_model=ApiResponse[ApprovalRequestResponse])
async def create_request(
    data: ApprovalRequestCreate,
    user: UserContext = Depends(require_permission("gov:write")),
    service: ApprovalService = Depends(get_approval_service)
):
    req = await service.create_request(data, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(req)

@router.post("/{request_id}/decision", response_model=ApiResponse[ApprovalRequestResponse])
async def make_decision(
    request_id: UUID,
    data: ApprovalDecision,
    user: UserContext = Depends(require_permission("gov:write")), # Specific roles checked in service
    service: ApprovalService = Depends(get_approval_service)
):
    req = await service.make_decision(request_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(req)

@router.get("/status")
async def get_status(
    object_type: str,
    object_id: UUID,
    user: UserContext = Depends(require_permission("gov:read")),
    service: ApprovalService = Depends(get_approval_service)
):
    status = await service.get_approval_status(object_type, object_id, user.tenant_id)
    return ApiResponse.ok(status)
