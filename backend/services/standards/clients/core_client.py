import httpx
import structlog
from config import settings

logger = structlog.get_logger()

class CoreClient:
    def __init__(self):
        self.base_url = settings.CORE_SERVICE_URL
        self._client = httpx.AsyncClient(timeout=10.0)

    async def resolve_owner(self, position_id: str, context: dict, tenant_id: str) -> str:
        url = f"{self.base_url}/api/v1/core/assignments/resolve-owner"
        try:
            response = await self._client.post(
                url, 
                json={"position_id": position_id, "context": context},
                headers={"X-Tenant-ID": tenant_id}
            )
            response.raise_for_status()
            data = response.json()
            return data["data"]["person_id"]
        except httpx.HTTPError as e:
            logger.error("core_client_error", error=str(e), url=url)
            raise

core_client = CoreClient()
