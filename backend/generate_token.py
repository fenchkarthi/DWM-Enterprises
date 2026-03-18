from uuid import UUID
from dwm_shared.auth.jwt import create_access_token

tenant_id = UUID('11111111-1111-1111-1111-111111111111')
user_id = UUID('1456a2bb-b210-4ea2-9721-65fde91d293d') # or any UUID

payload = {
    "sub": str(user_id),
    "tenant_id": str(tenant_id),
    "email": "admin@dwm.local",
    "role": "PLATFORM_ADMIN"
}

token = create_access_token(data=payload)
print("\n" + "="*50)
print("YOUR JWT ACCESS TOKEN:")
print("="*50)
print(token)
print("="*50 + "\n")
