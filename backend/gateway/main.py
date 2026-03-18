from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from middleware.correlation import CorrelationIdMiddleware
from middleware.jwt_validator import JWTValidatorMiddleware
from router import router
from config import settings
import structlog

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

app = FastAPI(title="DWM API Gateway", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.CORS_ORIGINS.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(JWTValidatorMiddleware)

app.include_router(router)
