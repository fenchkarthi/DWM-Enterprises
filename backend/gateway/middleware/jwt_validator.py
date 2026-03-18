from fastapi import Request
from jose import jwt, JWTError
from starlette.middleware.base import BaseHTTPMiddleware
from config import settings

class JWTValidatorMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        public_paths = ["/health", "/metrics", "/api/v1/core/auth/login", "/api/v1/core/auth/refresh"]
        
        if any(request.url.path.startswith(p) for p in public_paths) or request.method == "OPTIONS":
            return await call_next(request)
            
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            # We let downstream handle 401s if they want, but checking here is an option.
            return await call_next(request)
            
        token = auth_header.split(" ")[1]
        try:
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
            request.state.user = payload
            request.state.tenant_id = payload.get("tenant_id")
        except JWTError:
            pass # Downstream will reject invalid tokens
            
        return await call_next(request)
