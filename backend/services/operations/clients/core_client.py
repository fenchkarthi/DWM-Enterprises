import httpx
import structlog
from config import settings

logger = structlog.get_logger()

class CoreClient:
    def __init__(self):
        self.base_url = settings.CORE_SERVICE_URL
        self._client = httpx.AsyncClient(timeout=10.0)

    async def get_user_profile(self, tenant_id: str, token: str) -> dict:
        url = f"{self.base_url}/api/v1/core/auth/me"
        try:
            response = await self._client.get(
                url, 
                headers={"X-Tenant-ID": tenant_id, "Authorization": f"Bearer {token}"}
            )
            response.raise_for_status()
            data = response.json()
            return data["data"]
        except httpx.HTTPError as e:
            logger.error("core_client_error", error=str(e), url=url)
            raise

core_client = CoreClient()
