from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.processes import Process

class ProcessRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        
    async def create(self, process: Process) -> Process:
        self.db.add(process)
        await self.db.flush()
        return process
        
    async def get_by_id(self, process_id: UUID, tenant_id: UUID) -> Process | None:
        stmt = select(Process).where(Process.process_id == process_id, Process.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()
        
    async def update(self, process: Process) -> Process:
        process.version_no += 1
        await self.db.flush()
        return process
        
    async def list_all(self, tenant_id: UUID) -> Sequence[Process]:
        stmt = select(Process).where(Process.tenant_id == tenant_id, Process.active_flag == True)
        result = await self.db.execute(stmt)
        return result.scalars().all()
