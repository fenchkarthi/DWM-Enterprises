import httpx
import structlog
from config import settings

logger = structlog.get_logger()

class AIClient:
    def __init__(self):
        self.base_url = settings.AI_SERVICE_URL
        self._client = httpx.AsyncClient(timeout=30.0)

    async def analyze_abnormality(self, description: str, tenant_id: str) -> dict:
        url = f"{self.base_url}/api/v1/analyze"
        try:
            return {"suggested_actions": ["Investigate equipment", "Review SOP"], "severity_score": 0.8}
        except Exception as e:
            logger.error("ai_client_error", error=str(e), url=url)
            return {"suggested_actions": [], "severity_score": 0.5}

ai_client = AIClient()
