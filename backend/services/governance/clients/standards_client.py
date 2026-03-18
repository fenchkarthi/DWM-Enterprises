import httpx
import structlog
from config import settings

logger = structlog.get_logger()

class StandardsClient:
    def __init__(self):
        self.base_url = settings.STANDARDS_SERVICE_URL
        self._client = httpx.AsyncClient(timeout=10.0)

    async def get_process(self, process_id: str, tenant_id: str) -> dict:
        url = f"{self.base_url}/api/v1/standards/processes" # Simplified for this demo
        try:
            response = await self._client.get(
                url, 
                headers={"X-Tenant-ID": tenant_id}
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error("standards_client_error", error=str(e), url=url)
            raise

standards_client = StandardsClient()
