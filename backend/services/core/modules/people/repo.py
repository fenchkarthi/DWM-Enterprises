from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.assignments import Person

class PeopleRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        
    async def create(self, tenant_id: UUID, data: dict) -> Person:
        person = Person(**data, tenant_id=tenant_id)
        self.db.add(person)
        await self.db.flush()
        return person
        
    async def get_by_id(self, person_id: UUID) -> Person | None:
        stmt = select(Person).where(Person.id == person_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_all(self, tenant_id: UUID) -> Sequence[Person]:
        stmt = select(Person).where(Person.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def update(self, person_id: UUID, data: dict) -> Person | None:
        person = await self.get_by_id(person_id)
        if not person:
            return None
        for key, value in data.items():
            setattr(person, key, value)
        await self.db.flush()
        return person
