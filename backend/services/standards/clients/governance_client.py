import httpx
import structlog
from config import settings

logger = structlog.get_logger()

class GovernanceClient:
    def __init__(self):
        self.base_url = settings.GOVERNANCE_SERVICE_URL
        self._client = httpx.AsyncClient(timeout=10.0)

    async def get_approval_status(self, object_type: str, object_id: str, tenant_id: str) -> dict:
        url = f"{self.base_url}/api/v1/governance/approvals/status"
        try:
            response = await self._client.get(
                url, 
                params={"object_type": object_type, "object_id": object_id},
                headers={"X-Tenant-ID": tenant_id}
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error("governance_client_error", error=str(e), url=url)
            raise

governance_client = GovernanceClient()
