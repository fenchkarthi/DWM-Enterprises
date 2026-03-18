from pydantic_settings import BaseSettings, SettingsConfigDict

class GatewaySettings(BaseSettings):
    CORE_SERVICE_URL: str = "http://core-service:8001"
    STANDARDS_SERVICE_URL: str = "http://standards-service:8002"
    OPERATIONS_SERVICE_URL: str = "http://operations-service:8003"
    GOVERNANCE_SERVICE_URL: str = "http://governance-service:8004"
    JWT_SECRET_KEY: str = "change-this-in-production-min-32-chars"
    JWT_ALGORITHM: str = "HS256"
    ENVIRONMENT: str = "development"
    CORS_ORIGINS: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = GatewaySettings()
