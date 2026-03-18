from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import RevisionRequestCreate, RevisionRequestUpdate, RevisionRequestResponse
from .repo import RevisionRepository
from .service import RevisionService

router = APIRouter()

def get_revision_service(db: AsyncSession = Depends(get_db)) -> RevisionService:
    return RevisionService(RevisionRepository(db))

@router.post("/", response_model=ApiResponse[RevisionRequestResponse])
async def create_request(
    data: RevisionRequestCreate,
    user: UserContext = Depends(require_permission("gov:write")),
    service: RevisionService = Depends(get_revision_service)
):
    req = await service.create_request(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(req)

@router.put("/{revision_id}/close", response_model=ApiResponse[RevisionRequestResponse])
async def close_request(
    revision_id: UUID,
    data: RevisionRequestUpdate,
    user: UserContext = Depends(require_permission("gov:write")),
    service: RevisionService = Depends(get_revision_service)
):
    req = await service.close_request(revision_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(req)
