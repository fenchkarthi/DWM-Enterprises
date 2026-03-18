from pydantic_settings import BaseSettings, SettingsConfigDict
from dwm_shared.auth.jwt import JWT_SECRET_KEY, JWT_ALGORITHM

class StandardsSettings(BaseSettings):
    SERVICE_NAME: str = "standards-service"
    DATABASE_URL: str = "postgresql+asyncpg://DWMUSERDEV:ymVljU%40eSYjRMs%402kc-u@10.2.1.4:5432/dwm_enterprise_dev"
    REDIS_URL: str = "redis://localhost:6379/0"
    CORE_SERVICE_URL: str = "http://localhost:8001"
    GOVERNANCE_SERVICE_URL: str = "http://localhost:8004"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = StandardsSettings()
