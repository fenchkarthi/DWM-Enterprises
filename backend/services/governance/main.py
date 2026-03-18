from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from config import settings
import structlog
from dwm_shared.utils.exceptions import DWMException

from modules.approvals.router import router as approvals_router
from modules.revisions.router import router as revisions_router
from modules.impact.router import router as impact_router
from modules.audit.router import router as audit_router
from modules.notifications.router import router as notifications_router

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

app = FastAPI(title="DWM Governance Service", version="1.0.0")

@app.exception_handler(DWMException)
async def dwm_exception_handler(request: Request, exc: DWMException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "errors": [{"code": exc.code, "message": exc.message}]}
    )

app.include_router(approvals_router, prefix="/api/v1/governance/approvals", tags=["approvals"])
app.include_router(revisions_router, prefix="/api/v1/governance/revisions", tags=["revisions"])
app.include_router(impact_router, prefix="/api/v1/governance/impact", tags=["impact"])
app.include_router(audit_router, prefix="/api/v1/governance/audit", tags=["audit"])
app.include_router(notifications_router, prefix="/api/v1/governance/notifications", tags=["notifications"])

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "governance"}
