from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from config import settings
import structlog
from dwm_shared.utils.exceptions import DWMException

from modules.processes.router import router as processes_router
from modules.pfc.router import router as pfc_router
from modules.sop.router import router as sop_router
from modules.measures.router import router as measures_router

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

app = FastAPI(title="DWM Standards Service", version="1.0.0")

@app.exception_handler(DWMException)
async def dwm_exception_handler(request: Request, exc: DWMException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "errors": [{"code": exc.code, "message": exc.message}]}
    )

app.include_router(processes_router, prefix="/api/v1/standards/processes", tags=["processes"])
app.include_router(pfc_router, prefix="/api/v1/standards/pfc", tags=["pfc"])
app.include_router(sop_router, prefix="/api/v1/standards/sop", tags=["sop"])
app.include_router(measures_router, prefix="/api/v1/standards/measures", tags=["measures"])

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "standards"}
