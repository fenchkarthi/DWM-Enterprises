from fastapi import APIRouter, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import get_current_user, UserContext
from .schemas import LoginRequest, TokenResponse, UserProfileResponse
from .repo import AuthRepository
from .service import AuthService

router = APIRouter()

def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(AuthRepository(db))

@router.post("/login", response_model=ApiResponse[TokenResponse])
async def login(
    data: LoginRequest,
    x_tenant_id: UUID = Header(...),
    service: AuthService = Depends(get_auth_service)
):
    tokens = await service.authenticate_user(data, x_tenant_id)
    return ApiResponse.ok(tokens)

@router.get("/me", response_model=ApiResponse[UserProfileResponse])
async def get_me(user: UserContext = Depends(get_current_user)):
    return ApiResponse.ok(UserProfileResponse(
        user_account_id=user.user_id,
        username=user.email.split("@")[0], # Simplification
        email=user.email,
        role=user.role,
        status="ACTIVE"
    ))
