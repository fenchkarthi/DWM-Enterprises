from uuid import UUID
from passlib.context import CryptContext
import hashlib
from datetime import datetime, timedelta
from dwm_shared.auth.jwt import create_access_token, create_refresh_token
from dwm_shared.utils.exceptions import ForbiddenError
from dwm_shared.models.auth import RefreshToken
from .repo import AuthRepository
from .schemas import LoginRequest, TokenResponse

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    def __init__(self, repo: AuthRepository):
        self.repo = repo

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    async def authenticate_user(self, data: LoginRequest, tenant_id: UUID) -> TokenResponse:
        user = await self.repo.get_user_by_email(data.email, tenant_id)
        if not user or not self.verify_password(data.password, user.password_hash):
            raise ForbiddenError("Invalid email or password")
            
        if user.status != "ACTIVE":
            raise ForbiddenError("Account is inactive")

        # Generate tokens
        payload = {
            "sub": str(user.user_account_id),
            "tenant_id": str(user.tenant_id),
            "email": user.email,
            "role": user.role,
            "position_id": str(user.position_id) if user.position_id else None
        }
        
        access_token = create_access_token(payload)
        refresh_token = create_refresh_token(payload)
        
        # Hash and store refresh token
        token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
        rt = RefreshToken(
            user_id=user.user_account_id,
            token_hash=token_hash,
            expires_at=datetime.utcnow() + timedelta(days=7) # Matches env REFRESH_TOKEN_TTL
        )
        await self.repo.save_refresh_token(rt)
        
        return TokenResponse(access_token=access_token, refresh_token=refresh_token)
