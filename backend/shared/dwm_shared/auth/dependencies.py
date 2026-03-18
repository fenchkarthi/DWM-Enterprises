from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dwm_shared.auth.jwt import decode_access_token
from dwm_shared.utils.exceptions import ForbiddenError

security = HTTPBearer()

@dataclass
class UserContext:
    user_id: UUID
    tenant_id: UUID
    email: str
    role: str
    position_id: Optional[UUID] = None

# Rough permission map according to SKILL.md rules 
# {resource}:read / {resource}:write / {resource}:delete / {resource}:submit / {resource}:approve
PERMISSION_MAP = {
    "PLATFORM_ADMIN": ["*"],
    "TENANT_ADMIN": ["org:write", "users:write", "config:write", "standards:read"],
    "DEPARTMENT_HEAD": ["standards:read", "operations:write", "operations:approve", "standards:submit", "standards:write"],
    "MANAGER": ["standards:read", "standards:write", "standards:submit", "operations:write"],
    "SUPERVISOR": ["standards:read", "operations:write"],
    "OPERATOR": ["standards:read", "operations:read"], # Just examples
}

def has_permission(user: UserContext, required_permission: str) -> bool:
    if not user:
        return False
    user_permissions = PERMISSION_MAP.get(user.role, [])
    if "*" in user_permissions:
        return True
    
    # Check exact match or prefix match for {resource}:*
    parts = required_permission.split(":")
    resource = parts[0]
    
    if required_permission in user_permissions:
        return True
    if f"{resource}:*" in user_permissions:
        return True
    
    return False

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> UserContext:
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise ForbiddenError("Invalid or expired token")
    
    return UserContext(
        user_id=UUID(payload.get("sub")),
        tenant_id=UUID(payload.get("tenant_id")),
        email=payload.get("email"),
        role=payload.get("role"),
        position_id=UUID(payload.get("position_id")) if payload.get("position_id") else None
    )

def require_permission(required_permission: str):
    def permission_checker(user: UserContext = Depends(get_current_user)) -> UserContext:
        if not has_permission(user, required_permission):
            raise ForbiddenError(f"Requires permission: {required_permission}")
        return user
    return permission_checker

def require_role(required_role: list[str]):
    def role_checker(user: UserContext = Depends(get_current_user)) -> UserContext:
        if user.role not in required_role and user.role != "PLATFORM_ADMIN":
            raise ForbiddenError(f"Requires role: {required_role}")
        return user
    return role_checker
