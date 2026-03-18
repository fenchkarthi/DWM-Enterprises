from uuid import UUID
from dwm_shared.models.assignments import Person
from dwm_shared.utils.exceptions import NotFoundError
from dwm_shared.utils.audit import emit_audit
from dwm_shared.schemas.enums import EventType
from .repo import PeopleRepository

class PeopleService:
    def __init__(self, repo: PeopleRepository):
        self.repo = repo

    async def get_all(self, tenant_id: UUID):
        return await self.repo.get_all(tenant_id)

    async def get_by_id(self, person_id: UUID):
        person = await self.repo.get_by_id(person_id)
        if not person:
            raise NotFoundError("Person not found")
        return person

    async def create(self, tenant_id: UUID, data: dict):
        person = await self.repo.create(tenant_id, data)
        await emit_audit(tenant_id, EventType.PERSON_CREATED, str(person.id), "system", {"name": person.full_name})
        return person

    async def update(self, person_id: UUID, data: dict):
        person = await self.repo.update(person_id, data)
        if not person:
            raise NotFoundError("Person not found")
        return person
