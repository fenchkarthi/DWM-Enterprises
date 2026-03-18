from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, get_current_user
from .schemas import PersonCreate, PersonUpdate, PersonRead
from .repo import PeopleRepository
from .service import PeopleService

router = APIRouter(prefix="/people", tags=["People"])

async def get_service(db: AsyncSession = Depends(get_db)):
    return PeopleService(PeopleRepository(db))

@router.get("/", response_model=ApiResponse[list[PersonRead]])
async def list_people(
    user: UserContext = Depends(get_current_user),
    service: PeopleService = Depends(get_service)
):
    people = await service.get_all(user.tenant_id)
    return ApiResponse(data=people)

@router.post("/", response_model=ApiResponse[PersonRead])
async def create_person(
    data: PersonCreate,
    user: UserContext = Depends(get_current_user),
    service: PeopleService = Depends(get_service)
):
    person = await service.create(user.tenant_id, data.model_dump())
    return ApiResponse(data=person)

@router.get("/{person_id}", response_model=ApiResponse[PersonRead])
async def get_person(
    person_id: UUID,
    service: PeopleService = Depends(get_service)
):
    person = await service.get_by_id(person_id)
    return ApiResponse(data=person)
