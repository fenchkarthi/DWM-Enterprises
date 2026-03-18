from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from config import settings
import structlog
from dwm_shared.utils.exceptions import DWMException

from modules.auth.router import router as auth_router
from modules.organization.router import router as org_router
from modules.positions.router import router as position_router
from modules.role_sheets.router import router as rolesheet_router
from modules.people.router import router as people_router
from modules.assignments.router import router as assignment_router
from modules.config.router import router as config_router

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

app = FastAPI(title="DWM Core Service", version="1.0.0")

@app.exception_handler(DWMException)
async def dwm_exception_handler(request: Request, exc: DWMException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "errors": [{"code": exc.code, "message": exc.message}]}
    )

app.include_router(auth_router, prefix="/api/v1/core/auth", tags=["auth"])
app.include_router(org_router, prefix="/api/v1/core/organization", tags=["organization"])
app.include_router(position_router, prefix="/api/v1/core/positions", tags=["positions"])
app.include_router(rolesheet_router, prefix="/api/v1/core/role-sheets", tags=["role-sheets"])
app.include_router(people_router, prefix="/api/v1/core/people", tags=["people"])
app.include_router(assignment_router, prefix="/api/v1/core/assignments", tags=["assignments"])
app.include_router(config_router, prefix="/api/v1/core/config", tags=["config"])

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "core"}
