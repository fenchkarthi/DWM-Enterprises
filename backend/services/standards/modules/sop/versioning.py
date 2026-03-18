import json
from uuid import UUID
from datetime import datetime
from dwm_shared.models.standardization import SOP, SOPStep, StandardVersion
from dwm_shared.schemas.enums import StandardStatus
from dwm_shared.utils.exceptions import ConflictError
from .repo import SOPRepository

class SOPVersioningService:
    def __init__(self, repo: SOPRepository):
        self.repo = repo

    async def create_snapshot(self, sop: SOP, steps: list[SOPStep], actor_id: UUID, change_summary: str) -> StandardVersion:
        if sop.status != StandardStatus.APPROVED:
            raise ConflictError("Cannot publish an SOP that is not APPROVED.")
            
        # Get active version to deprecate it
        active_ver = await self.repo.get_active_version(sop.sop_id, sop.tenant_id)
        if active_ver:
            active_ver.is_active = False
            active_ver.superseded_at = datetime.utcnow()
            active_ver.superseded_by_version = sop.version_no
            await self.repo.db.flush()

        # Build snapshot payload
        payload = {
            "sop_id": str(sop.sop_id),
            "process_id": str(sop.process_id),
            "title": sop.title,
            "description": sop.description,
            "steps": [
                {
                    "step_number": s.step_number,
                    "title": s.title,
                    "description": s.description,
                    "pfc_node_id": str(s.pfc_node_id) if s.pfc_node_id else None
                } for s in steps
            ]
        }

        # Create new version
        new_version = StandardVersion(
            tenant_id=sop.tenant_id,
            standard_type="SOP",
            standard_id=sop.sop_id,
            version_no=sop.version_no,
            published_by=actor_id,
            snapshot_json=payload,
            change_summary=change_summary,
            is_active=True
        )
        
        sop.status = StandardStatus.PUBLISHED
        return await self.repo.create_version(new_version)
