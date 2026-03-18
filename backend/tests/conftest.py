import pytest
import pytest_asyncio
from uuid import uuid4
from dwm_shared.auth.jwt import create_access_token
from dwm_shared.schemas.enums import UserRole

@pytest.fixture
def tenant_id():
    return uuid4()

@pytest.fixture
def admin_user_id():
    return uuid4()

@pytest.fixture
def admin_token(admin_user_id, tenant_id):
    return create_access_token(
        data={"sub": str(admin_user_id), "tenant_id": str(tenant_id), "role": UserRole.GLOBAL_ADMIN}
    )

@pytest.fixture
def admin_headers(admin_token, tenant_id):
    return {
        "Authorization": f"Bearer {admin_token}",
        "X-Tenant-ID": str(tenant_id)
    }

class MockRepo:
    def __init__(self):
        self.data = {}
