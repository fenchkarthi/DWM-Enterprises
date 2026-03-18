from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Sequence
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import ProcessCreate, ProcessUpdate, ProcessResponse
from .repo import ProcessRepository
from .service import ProcessService

router = APIRouter()

def get_process_service(db: AsyncSession = Depends(get_db)) -> ProcessService:
    return ProcessService(ProcessRepository(db))

@router.post("/", response_model=ApiResponse[ProcessResponse])
async def create_process(
    data: ProcessCreate,
    user: UserContext = Depends(require_permission("standards:write")),
    service: ProcessService = Depends(get_process_service)
):
    proc = await service.create_process(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(proc)

@router.put("/{process_id}", response_model=ApiResponse[ProcessResponse])
async def update_process(
    process_id: UUID,
    data: ProcessUpdate,
    user: UserContext = Depends(require_permission("standards:write")),
    service: ProcessService = Depends(get_process_service)
):
    proc = await service.update_process(process_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(proc)

@router.get("/", response_model=ApiResponse[list[ProcessResponse]])
async def list_processes(
    user: UserContext = Depends(require_permission("standards:read")),
    service: ProcessService = Depends(get_process_service)
):
    procs = await service.repo.list_all(user.tenant_id)
    return ApiResponse.ok(list(procs))
