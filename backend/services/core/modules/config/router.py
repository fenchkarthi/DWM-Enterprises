from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import TenantConfigCreate, TenantConfigResponse
from .repo import ConfigRepository
from .service import ConfigService

router = APIRouter()

def get_config_service(db: AsyncSession = Depends(get_db)) -> ConfigService:
    return ConfigService(ConfigRepository(db))

@router.post("/", response_model=ApiResponse[TenantConfigResponse])
async def set_config(
    data: TenantConfigCreate,
    user: UserContext = Depends(require_permission("config:write")),
    service: ConfigService = Depends(get_config_service)
):
    config = await service.set_config(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(config)

@router.get("/{module}/{key}")
async def get_config(
    module: str,
    key: str,
    user: UserContext = Depends(require_permission("config:read")),
    service: ConfigService = Depends(get_config_service)
):
    val = await service.get_config(module, key, user.tenant_id)
    if val is None:
        raise HTTPException(status_code=404)
    return ApiResponse.ok(val)
