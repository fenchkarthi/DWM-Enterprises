from uuid import UUID
from dwm_shared.models.roles import RoleSheet
from dwm_shared.utils.audit import emit_audit
from .repo import RoleSheetRepository
from .composer import RoleProfileComposer
from .schemas import RoleSheetCreate, EffectiveRoleProfile

class RoleSheetService:
    def __init__(self, repo: RoleSheetRepository):
        self.repo = repo
        self.composer = RoleProfileComposer(repo)

    async def create_role_sheet(self, data: RoleSheetCreate, tenant_id: UUID, actor_id: UUID) -> RoleSheet:
        sheet = RoleSheet(
            tenant_id=tenant_id,
            level=data.level,
            parent_role_sheet_id=data.parent_role_sheet_id,
            position_id=data.position_id,
            org_unit_id=data.org_unit_id,
            purpose=data.purpose,
            authority_matrix_json=data.authority_matrix_json,
            competency_requirements_json=data.competency_requirements_json,
            effective_from=data.effective_from,
            effective_to=data.effective_to
        )
        created = await self.repo.create(sheet)
        await emit_audit(self.repo.db, "CREATE", "role_sheet", sheet.role_sheet_id, actor_id, tenant_id, new_value=data.model_dump(mode='json'))
        return created

    async def get_effective_profile(self, position_id: UUID, tenant_id: UUID) -> EffectiveRoleProfile:
        return await self.composer.build_effective_profile(position_id, tenant_id)
