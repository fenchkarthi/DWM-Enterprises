from uuid import UUID
from .repo import RoleSheetRepository
from .schemas import EffectiveRoleProfile

class RoleProfileComposer:
    def __init__(self, repo: RoleSheetRepository):
        self.repo = repo
        
    async def build_effective_profile(self, position_id: UUID, tenant_id: UUID) -> EffectiveRoleProfile:
        sheets = await self.repo.list_for_position(position_id, tenant_id)
        
        merged_purpose = ""
        merged_resps = []
        inherited_ids = []
        
        for sheet in sheets:
            if sheet.purpose:
                merged_purpose += sheet.purpose + " "
            inherited_ids.append(sheet.role_sheet_id)
            
            resps = await self.repo.get_responsibilities(sheet.role_sheet_id, tenant_id)
            for r in resps:
                merged_resps.append({
                    "type": r.responsibility_type,
                    "description": r.description
                })
                
        return EffectiveRoleProfile(
            position_id=position_id,
            merged_purpose=merged_purpose.strip(),
            merged_responsibilities=merged_resps,
            inherited_role_sheets=inherited_ids
        )
