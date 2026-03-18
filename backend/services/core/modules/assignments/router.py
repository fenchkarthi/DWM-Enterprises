from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import AssignmentCreate, OwnershipResolutionRequest
from .repo import AssignmentRepository
from .service import AssignmentService

router = APIRouter()

def get_assignment_service(db: AsyncSession = Depends(get_db)) -> AssignmentService:
    return AssignmentService(AssignmentRepository(db))

@router.post("/")
async def create_assignment(
    data: AssignmentCreate,
    user: UserContext = Depends(require_permission("org:write")),
    service: AssignmentService = Depends(get_assignment_service)
):
    assignment = await service.create_assignment(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(str(assignment.assignment_id))

@router.post("/resolve-owner")
async def resolve_owner(
    data: OwnershipResolutionRequest,
    user: UserContext = Depends(require_permission("org:read")),
    service: AssignmentService = Depends(get_assignment_service)
):
    owner_person_id = await service.get_effective_owner(data.position_id, data.context, user.tenant_id)
    return ApiResponse.ok({"person_id": str(owner_person_id)})
