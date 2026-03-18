from pydantic_settings import BaseSettings, SettingsConfigDict
from dwm_shared.auth.jwt import JWT_SECRET_KEY, JWT_ALGORITHM

class OperationsSettings(BaseSettings):
    SERVICE_NAME: str = "operations-service"
    DATABASE_URL: str = "postgresql+asyncpg://DWMUSERDEV:ymVljU%40eSYjRMs%402kc-u@10.2.1.4:5432/dwm_enterprise_dev"
    REDIS_URL: str = "redis://localhost:6379/0"
    CORE_SERVICE_URL: str = "http://localhost:8001"
    STANDARDS_SERVICE_URL: str = "http://localhost:8002"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    AI_SERVICE_URL: str = "http://ai-service:5000" # Placeholder for future AI agent integration
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = OperationsSettings()
