import httpx
from fastapi import APIRouter, Request, Response, HTTPException
from config import settings
import structlog

logger = structlog.get_logger()
router = APIRouter()

# Client session for reverse proxy
client = httpx.AsyncClient(timeout=30.0)

SERVICE_MAP = {
    "core": settings.CORE_SERVICE_URL,
    "standards": settings.STANDARDS_SERVICE_URL,
    "operations": settings.OPERATIONS_SERVICE_URL,
    "governance": settings.GOVERNANCE_SERVICE_URL,
}

async def reverse_proxy(request: Request, service_name: str, path: str):
    base_url = SERVICE_MAP.get(service_name)
    if not base_url:
        raise HTTPException(status_code=404, detail="Service not found")

    url = f"{base_url}/{path}"
    headers = dict(request.headers)
    headers.pop("host", None) # Let httpx set the host
    
    # Inject correlation ID if available
    if hasattr(request.state, "correlation_id"):
        headers["X-Correlation-ID"] = request.state.correlation_id
        
    # Inject tenant ID if available from JWT middleware
    if hasattr(request.state, "tenant_id") and request.state.tenant_id:
        headers["X-Tenant-ID"] = str(request.state.tenant_id)

    try:
        body = await request.body()
        response = await client.request(
            method=request.method,
            url=url,
            headers=headers,
            content=body,
            params=request.query_params,
        )
        return Response(
            content=response.content,
            status_code=response.status_code,
            headers=dict(response.headers)
        )
    except httpx.RequestError as exc:
        logger.error("gateway.request_failed", service=service_name, url=url, error=str(exc))
        raise HTTPException(status_code=503, detail="Service unavailable")

@router.api_route("/api/v1/{service_name}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_api(service_name: str, path: str, request: Request):
    return await reverse_proxy(request, service_name, path)

@router.get("/health")
async def health_check():
    return {"status": "ok", "service": "gateway"}
