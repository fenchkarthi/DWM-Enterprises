from fastapi import APIRouter, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import OrgUnitCreate, OrgUnitUpdate, OrgUnitResponse, OrgTreeResponse
from .repo import OrgRepository
from .service import OrgService

router = APIRouter()

def get_org_service(db: AsyncSession = Depends(get_db)) -> OrgService:
    return OrgService(OrgRepository(db))

@router.post("/", response_model=ApiResponse[OrgUnitResponse])
async def create_org(
    data: OrgUnitCreate,
    user: UserContext = Depends(require_permission("org:write")),
    service: OrgService = Depends(get_org_service)
):
    org = await service.create_org_unit(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(org)

@router.put("/{org_id}", response_model=ApiResponse[OrgUnitResponse])
async def update_org(
    org_id: UUID,
    data: OrgUnitUpdate,
    user: UserContext = Depends(require_permission("org:write")),
    service: OrgService = Depends(get_org_service)
):
    org = await service.update_org_unit(org_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(org)

@router.delete("/{org_id}", response_model=ApiResponse[OrgUnitResponse])
async def deactivate_org(
    org_id: UUID,
    user: UserContext = Depends(require_permission("org:delete")),
    service: OrgService = Depends(get_org_service)
):
    org = await service.deactivate_org_unit(org_id, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(org)

@router.get("/tree", response_model=ApiResponse[list[OrgTreeResponse]])
async def get_org_tree(
    user: UserContext = Depends(require_permission("org:read")),
    service: OrgService = Depends(get_org_service)
):
    tree = await service.get_org_tree(user.tenant_id)
    return ApiResponse.ok(tree)
