from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.auth import UserAccount, RefreshToken

class AuthRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_by_email(self, email: str, tenant_id: UUID) -> UserAccount | None:
        stmt = select(UserAccount).where(UserAccount.email == email, UserAccount.tenant_id == tenant_id, UserAccount.active_flag == True)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_refresh_token(self, token_hash: str) -> RefreshToken | None:
        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash, RefreshToken.revoked == False)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def save_refresh_token(self, token: RefreshToken) -> RefreshToken:
        self.db.add(token)
        await self.db.flush()
        return token
