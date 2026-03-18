from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from config import settings
import structlog
from dwm_shared.utils.exceptions import DWMException

from modules.kpi_entry.router import router as kpi_router
from modules.cadence.router import router as cadence_router
from modules.abnormalities.router import router as abnormalities_router
from modules.pdca.router import router as pdca_router

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

app = FastAPI(title="DWM Operations Service", version="1.0.0")

@app.exception_handler(DWMException)
async def dwm_exception_handler(request: Request, exc: DWMException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "errors": [{"code": exc.code, "message": exc.message}]}
    )

app.include_router(kpi_router, prefix="/api/v1/operations/kpi-entries", tags=["kpi-entries"])
app.include_router(cadence_router, prefix="/api/v1/operations/cadence", tags=["cadence"])
app.include_router(abnormalities_router, prefix="/api/v1/operations/abnormalities", tags=["abnormalities"])
app.include_router(pdca_router, prefix="/api/v1/operations/pdca", tags=["pdca"])

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "operations"}
