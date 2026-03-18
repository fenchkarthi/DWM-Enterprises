from uuid import UUID
import json
from dwm_shared.models.configuration import TenantConfiguration
import redis.asyncio as redis
from config import settings
from .repo import ConfigRepository
from .schemas import TenantConfigCreate, TenantConfigUpdate

class ConfigService:
    def __init__(self, repo: ConfigRepository):
        self.repo = repo
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)

    def _get_cache_key(self, tenant_id: UUID, module: str, key: str) -> str:
        return f"config:{tenant_id}:{module}:{key}"

    async def _invalidate_cache(self, tenant_id: UUID, module: str, key: str):
        try:
            await self.redis.delete(self._get_cache_key(tenant_id, module, key))
        except Exception:
            pass

    async def set_config(self, data: TenantConfigCreate, tenant_id: UUID, actor_id: UUID) -> TenantConfiguration:
        existing = await self.repo.get_tenant_config(data.module, data.config_key, tenant_id)
        if existing:
            existing.config_value_json = data.config_value_json
            existing.updated_by = actor_id
            await self.repo.db.flush()
            config = existing
        else:
            config = TenantConfiguration(
                tenant_id=tenant_id,
                module=data.module,
                config_key=data.config_key,
                config_value_json=data.config_value_json,
                updated_by=actor_id
            )
            config = await self.repo.create_tenant_config(config)
            
        await self._invalidate_cache(tenant_id, data.module, data.config_key)
        return config

    async def get_config(self, module: str, key: str, tenant_id: UUID) -> dict | None:
        cache_key = self._get_cache_key(tenant_id, module, key)
        try:
            cached = await self.redis.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception:
            pass
            
        config = await self.repo.get_tenant_config(module, key, tenant_id)
        if config:
            try:
                await self.redis.set(cache_key, json.dumps(config.config_value_json), ex=3600)
            except Exception:
                pass
            return config.config_value_json
        return None
