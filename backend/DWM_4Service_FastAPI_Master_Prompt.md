# ╔══════════════════════════════════════════════════════════════════════╗
# ║   DWM PLATFORM — FASTAPI BACKEND (4-SERVICE ARCHITECTURE)            ║
# ║   Python · FastAPI · PostgreSQL · REST · Production-Ready v1         ║
# ╚══════════════════════════════════════════════════════════════════════╝

## ▸ PRIME DIRECTIVE
Build a **complete, production-ready Python FastAPI backend** for the
**SOP Flow Keeper** (Daily Work Management) platform using a **pragmatic
4-service microservices architecture**. Every file must be fully
implemented — zero stubs, zero placeholders, zero TODOs.

The 4 services are grouped by **deployment cadence and user persona**,
not by DDD domain purity. All services share one PostgreSQL database
(separate schemas). Inter-service communication is via **REST (httpx)**.
The architecture is designed to scale to 14 services later without
rewriting any business logic.

---

## ══════════════════════════════════════════
## SECTION 1 — ARCHITECTURE OVERVIEW
## ══════════════════════════════════════════

```
Internet
    │
    ▼
┌─────────────────────────────────────────────────────┐
│            API GATEWAY   :8000                       │
│  JWT validation · CORS · Rate limiting · Routing     │
│  Correlation ID · Tenant propagation · Health agg.   │
└────┬──────────────┬──────────────┬──────────────┬───┘
     │              │              │              │
     ▼              ▼              ▼              ▼
┌─────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│  CORE   │  │STANDARDS │  │OPERATIONS│  │GOVERNANCE│
│ :8001   │  │  :8002   │  │  :8003   │  │  :8004   │
│         │  │          │  │          │  │          │
│ Auth    │  │ Process  │  │ KPI      │  │ Approvals│
│ Org     │  │ PFC      │  │ Entry    │  │ Revisions│
│ Position│  │ SOP      │  │ Cadence  │  │ Impact   │
│ Role    │  │ Measures │  │ Abnorm.  │  │ Audit    │
│ Person  │  │ KPI Defn │  │ PDCA     │  │ Notifs   │
│ Assign  │  │ Versions │  │          │  │          │
│ Config  │  │ Attach.  │  │          │  │          │
└────┬────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘
     └────────────┴─────────────┴──────────────┘
                            │
              ┌─────────────▼──────────────┐
              │       PostgreSQL DB         │
              │  schema: core | standards   │
              │  schema: operations | gov   │
              └─────────────────────────────┘
              ┌─────────────────────────────┐
              │         Redis               │
              │  Rate limits · Config cache  │
              └─────────────────────────────┘
```

### Inter-Service Communication Rules
- Services call each other via **HTTP REST** using `httpx.AsyncClient`
- All calls go through service URL env vars (not hardcoded)
- Each service has a `clients/` folder with typed HTTP client wrappers
- Circuit breaker pattern: if a downstream service fails, return a
  graceful degraded response (not a 500 cascade)
- Timeout: 10s connect, 30s read on all inter-service calls

---

## ══════════════════════════════════════════
## SECTION 2 — PROJECT STRUCTURE
## ══════════════════════════════════════════

```
dwm-backend/
│
├── docker-compose.yml
├── docker-compose.override.yml      ← dev overrides (hot reload)
├── .env.example
├── Makefile
├── README.md
├── pytest.ini
│
├── shared/                          ← pip install -e ./shared
│   ├── pyproject.toml
│   └── dwm_shared/
│       ├── __init__.py
│       ├── db/
│       │   ├── __init__.py
│       │   ├── base.py              ← SQLAlchemy Base + mixins
│       │   └── session.py           ← async engine + get_db()
│       ├── models/                  ← ALL SQLAlchemy ORM models
│       │   ├── __init__.py
│       │   ├── auth.py
│       │   ├── organization.py
│       │   ├── roles.py
│       │   ├── assignments.py
│       │   ├── processes.py
│       │   ├── standardization.py
│       │   ├── measures.py
│       │   ├── governance.py
│       │   ├── operations.py
│       │   └── configuration.py
│       ├── schemas/
│       │   ├── __init__.py
│       │   ├── common.py            ← ApiResponse, Pagination, ErrorDetail
│       │   └── enums.py             ← ALL platform enums
│       ├── auth/
│       │   ├── __init__.py
│       │   ├── jwt.py               ← encode/decode/verify
│       │   └── dependencies.py      ← get_current_user, require_permission
│       ├── events/
│       │   ├── __init__.py
│       │   ├── types.py             ← All event type strings as constants
│       │   └── publisher.py         ← publish_event() writes to domain_events table
│       └── utils/
│           ├── __init__.py
│           ├── pagination.py
│           ├── audit.py             ← emit_audit() helper
│           └── exceptions.py        ← VersionConflictError, OwnershipGapError, etc.
│
├── migrations/                      ← Alembic (single migration set)
│   ├── alembic.ini
│   ├── env.py
│   └── versions/
│       ├── 0001_initial_tables.py
│       ├── 0002_indexes.py
│       ├── 0003_rls_policies.py
│       └── 0004_seed_demo_data.py
│
├── gateway/                         ← API Gateway (port 8000)
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py
│   ├── config.py
│   ├── router.py                    ← proxy routes
│   └── middleware/
│       ├── cors.py
│       ├── rate_limit.py
│       ├── correlation.py
│       └── jwt_validator.py
│
├── services/
│   ├── core/                        ← Core Service (port 8001)
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── modules/
│   │   │   ├── auth/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   └── repository.py
│   │   │   ├── organization/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   └── repository.py
│   │   │   ├── positions/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   └── repository.py
│   │   │   ├── role_sheets/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   ├── repository.py
│   │   │   │   └── composer.py      ← Role sheet inheritance composition
│   │   │   ├── people/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   └── repository.py
│   │   │   ├── assignments/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   ├── repository.py
│   │   │   │   └── ownership_resolver.py   ← THE critical algorithm
│   │   │   └── config/
│   │   │       ├── router.py
│   │   │       ├── schemas.py
│   │   │       ├── service.py
│   │   │       └── repository.py
│   │   └── clients/
│   │       └── governance_client.py ← HTTP client to call governance service
│   │
│   ├── standards/                   ← Standards Service (port 8002)
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── modules/
│   │   │   ├── processes/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   └── repository.py
│   │   │   ├── pfc/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   ├── repository.py
│   │   │   │   └── validator.py     ← PFC structure validation
│   │   │   ├── sop/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   ├── repository.py
│   │   │   │   └── versioning.py    ← snapshot + supersede logic
│   │   │   └── measures/
│   │   │       ├── router.py
│   │   │       ├── schemas.py
│   │   │       ├── service.py
│   │   │       ├── repository.py
│   │   │       └── rag_calculator.py
│   │   └── clients/
│   │       ├── core_client.py       ← verify positions, persons
│   │       └── governance_client.py ← submit for approval
│   │
│   ├── operations/                  ← Operations Service (port 8003)
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── modules/
│   │   │   ├── kpi_entry/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   └── repository.py
│   │   │   ├── cadence/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   └── repository.py
│   │   │   ├── abnormalities/
│   │   │   │   ├── router.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── service.py
│   │   │   │   ├── repository.py
│   │   │   │   └── stage_validator.py ← 10-stage transition rules
│   │   │   └── pdca/
│   │   │       ├── router.py
│   │   │       ├── schemas.py
│   │   │       ├── service.py
│   │   │       └── repository.py
│   │   └── clients/
│   │       ├── core_client.py
│   │       ├── standards_client.py
│   │       └── ai_client.py         ← calls ai-service or direct OpenAI
│   │
│   └── governance/                  ← Governance Service (port 8004)
│       ├── Dockerfile
│       ├── requirements.txt
│       ├── main.py
│       ├── config.py
│       ├── modules/
│       │   ├── approvals/
│       │   │   ├── router.py
│       │   │   ├── schemas.py
│       │   │   ├── service.py
│       │   │   ├── repository.py
│       │   │   └── workflow_resolver.py ← policy → steps
│       │   ├── revisions/
│       │   │   ├── router.py
│       │   │   ├── schemas.py
│       │   │   ├── service.py
│       │   │   └── repository.py
│       │   ├── impact/
│       │   │   ├── router.py
│       │   │   ├── schemas.py
│       │   │   ├── service.py
│       │   │   ├── repository.py
│       │   │   └── analyzer.py      ← dependency graph traversal
│       │   ├── audit/
│       │   │   ├── router.py
│       │   │   ├── schemas.py
│       │   │   ├── service.py
│       │   │   └── repository.py
│       │   └── notifications/
│       │       ├── router.py
│       │       ├── schemas.py
│       │       ├── service.py
│       │       └── repository.py
│       └── clients/
│           ├── core_client.py
│           └── standards_client.py
│
└── tests/
    ├── conftest.py
    ├── unit/
    │   ├── test_ownership_resolver.py
    │   ├── test_impact_analyzer.py
    │   ├── test_rag_calculator.py
    │   ├── test_pfc_validator.py
    │   ├── test_stage_validator.py
    │   └── test_workflow_resolver.py
    └── integration/
        ├── test_auth_flow.py
        ├── test_sop_lifecycle.py
        ├── test_approval_flow.py
        └── test_ownership_resolution.py
```

---

## ══════════════════════════════════════════
## SECTION 3 — TECH STACK & DEPENDENCIES
## ══════════════════════════════════════════

### requirements.txt (same for all 4 services + gateway)
```
fastapi==0.111.0
uvicorn[standard]==0.29.0
sqlalchemy[asyncio]==2.0.30
asyncpg==0.29.0
alembic==1.13.1
pydantic==2.7.1
pydantic-settings==2.2.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
httpx==0.27.0
python-multipart==0.0.9
aiofiles==23.2.1
redis==5.0.4
tenacity==8.3.0
structlog==24.1.0
prometheus-fastapi-instrumentator==6.1.0
pytest==8.2.0
pytest-asyncio==0.23.6
faker==24.0.0
```

### shared/pyproject.toml
```toml
[build-system]
requires = ["setuptools"]
build-backend = "setuptools.backends.legacy:build"

[project]
name = "dwm-shared"
version = "0.1.0"
dependencies = [
    "sqlalchemy[asyncio]>=2.0",
    "asyncpg>=0.29",
    "pydantic>=2.7",
    "pydantic-settings>=2.2",
    "python-jose[cryptography]>=3.3",
    "passlib[bcrypt]>=1.7",
    "structlog>=24.1",
    "redis>=5.0",
]

[tool.setuptools.packages.find]
where = ["."]
include = ["dwm_shared*"]
```

---

## ══════════════════════════════════════════
## SECTION 4 — SHARED LIBRARY (dwm_shared/)
## ══════════════════════════════════════════

### 4.1 shared/dwm_shared/db/base.py — SQLAlchemy Base + Mixins
```python
"""
Generate this file completely with:

from uuid import UUID, uuid4
from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, Boolean, Integer, DateTime, func, text
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class TenantMixin:
    tenant_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), nullable=False, index=True
    )

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

class VersionMixin:
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

class SoftDeleteMixin:
    active_flag: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

class DomainModel(Base, TenantMixin, TimestampMixin, VersionMixin, SoftDeleteMixin):
    __abstract__ = True
    # Every domain model gets: tenant_id, created_at, updated_at, version_no, active_flag
"""
```

### 4.2 shared/dwm_shared/db/session.py — Async Engine
```python
"""
Generate fully working async SQLAlchemy session management:

DATABASE_URL from env: postgresql+asyncpg://user:pass@host:5432/dbname

engine = create_async_engine(
    DATABASE_URL,
    pool_size=int(env DB_POOL_SIZE, default 10),
    max_overflow=int(env DB_MAX_OVERFLOW, default 20),
    pool_timeout=30,
    pool_recycle=3600,
    echo=env DB_ECHO == 'true',
    connect_args={
        "server_settings": {"application_name": SERVICE_NAME},
        # SSL for Azure PostgreSQL — reads DB_SSL_MODE env
    }
)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise

async def set_rls_context(session: AsyncSession, tenant_id: str) -> None:
    # Sets PostgreSQL local variable for RLS policies
    await session.execute(
        text("SET LOCAL app.tenant_id = :tid"),
        {"tid": str(tenant_id)}
    )
"""
```

### 4.3 shared/dwm_shared/schemas/common.py — Response Contracts
```python
"""
Generate complete Pydantic v2 schemas:

T = TypeVar('T')

class ErrorSeverity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    BLOCKING = "BLOCKING"

class ErrorDetail(BaseModel):
    code: str
    message: str
    field: Optional[str] = None
    severity: ErrorSeverity = ErrorSeverity.ERROR

class RequestMeta(BaseModel):
    request_id: str
    correlation_id: Optional[str] = None
    timestamp: str
    service: Optional[str] = None

class ApiResponse(BaseModel, Generic[T]):
    success: bool
    data: Optional[T] = None
    errors: List[ErrorDetail] = []
    meta: RequestMeta

    @classmethod
    def ok(cls, data: T, request_id: str = None, **meta_kwargs) -> ApiResponse[T]:
        return cls(
            success=True, data=data, errors=[],
            meta=RequestMeta(request_id=request_id or str(uuid4()),
                           timestamp=datetime.utcnow().isoformat(), **meta_kwargs)
        )

    @classmethod
    def fail(cls, errors: List[ErrorDetail], request_id: str = None) -> ApiResponse[None]:
        return cls(
            success=False, data=None, errors=errors,
            meta=RequestMeta(request_id=request_id or str(uuid4()),
                           timestamp=datetime.utcnow().isoformat())
        )

class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)

class PaginationMeta(BaseModel):
    page: int; page_size: int; total: int; total_pages: int

class PaginatedData(BaseModel, Generic[T]):
    items: List[T]
    pagination: PaginationMeta
"""
```

### 4.4 shared/dwm_shared/schemas/enums.py — All Platform Enums
```python
"""
Generate ALL enums as str Enum subclasses:

class UserRole(str, Enum):
    PLATFORM_ADMIN = "PLATFORM_ADMIN"
    ORG_ADMIN = "ORG_ADMIN"
    PROCESS_OWNER = "PROCESS_OWNER"
    STANDARD_AUTHOR = "STANDARD_AUTHOR"
    REVIEWER_APPROVER = "REVIEWER_APPROVER"
    OPERATOR = "OPERATOR"

class OrgUnitType(str, Enum):
    ENTERPRISE = "ENTERPRISE"
    SITE = "SITE"
    PLANT = "PLANT"
    DEPARTMENT = "DEPARTMENT"
    LINE = "LINE"
    WORK_CELL = "WORK_CELL"
    SHIFT = "SHIFT"
    AREA = "AREA"

class StandardStatus(str, Enum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    APPROVED = "APPROVED"
    EFFECTIVE = "EFFECTIVE"
    SUPERSEDED = "SUPERSEDED"
    RETIRED = "RETIRED"
    REWORK = "REWORK"

class AssignmentType(str, Enum):
    PERMANENT = "PERMANENT"
    TEMPORARY = "TEMPORARY"
    ACTING = "ACTING"
    DELEGATED = "DELEGATED"

class MeasureType(str, Enum):
    KPI = "KPI"; MP = "MP"; MOP = "MOP"; CP = "CP"

class RAGStatus(str, Enum):
    GREEN = "GREEN"; AMBER = "AMBER"; RED = "RED"

class AbnormalityStage(str, Enum):
    RAISED = "RAISED"
    AI_CLASSIFIED = "AI_CLASSIFIED"
    VERIFIED = "VERIFIED"
    PENDING_RCA = "PENDING_RCA"
    RCA_SUBMITTED = "RCA_SUBMITTED"
    ACTIONS_ASSIGNED = "ACTIONS_ASSIGNED"
    ACTIONS_COMPLETED = "ACTIONS_COMPLETED"
    ACTIONS_VERIFIED = "ACTIONS_VERIFIED"
    SOP_LINKED = "SOP_LINKED"
    CLOSED = "CLOSED"

class AbnormalitySeverity(str, Enum):
    CRITICAL = "CRITICAL"; HIGH = "HIGH"; MEDIUM = "MEDIUM"; LOW = "LOW"

class ApprovalStatus(str, Enum):
    PENDING_REVIEW = "PENDING_REVIEW"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"

class ApprovalDecision(str, Enum):
    APPROVE = "APPROVE"; REJECT = "REJECT"; REQUEST_CHANGES = "REQUEST_CHANGES"

class ImpactSeverity(str, Enum):
    INFORMATIONAL = "INFORMATIONAL"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    APPROVAL_REQUIRED = "APPROVAL_REQUIRED"
    ACTIVATION_BLOCKED = "ACTIVATION_BLOCKED"

class PFCNodeType(str, Enum):
    START = "START"; END = "END"; PROCESS = "PROCESS"
    DECISION = "DECISION"; DOCUMENT = "DOCUMENT"; IO = "IO"

class RoleSheetLevel(str, Enum):
    ENTERPRISE = "ENTERPRISE"; SITE = "SITE"
    DEPARTMENT = "DEPARTMENT"; POSITION = "POSITION"

class MeasureSourceType(str, Enum):
    MANUAL = "MANUAL"; CALCULATED = "CALCULATED"; SYSTEM = "SYSTEM"

class NotificationChannel(str, Enum):
    IN_APP = "IN_APP"; EMAIL = "EMAIL"

class EventType(str, Enum):
    # Org
    ORG_UNIT_CREATED = "OrganizationUnitCreated"
    ORG_UNIT_UPDATED = "OrganizationUnitUpdated"
    ORG_UNIT_DEACTIVATED = "OrganizationUnitDeactivated"
    # Assignment
    ASSIGNMENT_ACTIVATED = "AssignmentActivated"
    ASSIGNMENT_DEACTIVATED = "AssignmentDeactivated"
    OWNERSHIP_GAP_DETECTED = "OwnershipGapDetected"
    # Standards
    PROCESS_CREATED = "ProcessCreated"
    SOP_CREATED = "SOPCreated"
    SOP_SUBMITTED = "SOPSubmittedForApproval"
    STANDARD_ACTIVATED = "StandardActivated"
    STANDARD_SUPERSEDED = "StandardSuperseded"
    MEASURE_PUBLISHED = "MeasurePublished"
    # Governance
    APPROVAL_REQUESTED = "ApprovalRequested"
    APPROVAL_STEP_ADVANCED = "ApprovalStepAdvanced"
    APPROVAL_COMPLETED = "ApprovalCompleted"
    APPROVAL_REJECTED = "ApprovalRejected"
    REVISION_DRAFT_CREATED = "RevisionDraftCreated"
    IMPACT_ANALYSIS_GENERATED = "ImpactAnalysisGenerated"
    # Operations
    ABNORMALITY_RAISED = "AbnormalityRaised"
    ABNORMALITY_STAGE_ADVANCED = "AbnormalityStageAdvanced"
    KPI_RED_DETECTED = "KPIRedDetected"
    CADENCE_MEETING_CLOSED = "CadenceMeetingClosed"
"""
```

### 4.5 shared/dwm_shared/auth/jwt.py — JWT Implementation
```python
"""
Generate complete JWT module:

SECRET_KEY from env JWT_SECRET_KEY
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_SECONDS = int(env ACCESS_TOKEN_TTL, default 3600)
REFRESH_TOKEN_EXPIRE_SECONDS = int(env REFRESH_TOKEN_TTL, default 604800)

def create_access_token(
    user_id: str,
    tenant_id: str,
    role: str,
    permissions: list[str],
    position_id: str | None = None
) -> str:
    payload = {
        "sub": user_id,
        "tenant_id": tenant_id,
        "role": role,
        "permissions": permissions,
        "position_id": position_id,
        "type": "access",
        "jti": str(uuid4()),
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(seconds=ACCESS_TOKEN_EXPIRE_SECONDS)
    }
    return jose.jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(user_id: str) -> tuple[str, str]:
    # Returns (raw_token, token_hash)
    # raw_token stored in cookie / returned to client
    # token_hash stored in DB
    jti = str(uuid4())
    payload = {
        "sub": user_id, "jti": jti, "type": "refresh",
        "exp": datetime.utcnow() + timedelta(seconds=REFRESH_TOKEN_EXPIRE_SECONDS)
    }
    raw = jose.jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    token_hash = hashlib.sha256(raw.encode()).hexdigest()
    return raw, token_hash

def decode_access_token(token: str) -> dict:
    # Raises HTTPException(401) on expired, invalid, wrong type
    try:
        payload = jose.jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(401, "Invalid token type")
        return payload
    except jose.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jose.JWTError:
        raise HTTPException(401, "Invalid token")
"""
```

### 4.6 shared/dwm_shared/auth/dependencies.py — FastAPI Dependencies
```python
"""
Generate all FastAPI dependency functions:

PERMISSION_MAP = {
    "PLATFORM_ADMIN": ["*"],
    "ORG_ADMIN": ["org:*", "position:*", "person:*", "assignment:*", "rolesheet:*"],
    "PROCESS_OWNER": ["process:*", "pfc:*", "sop:read", "sop:submit", "measure:*"],
    "STANDARD_AUTHOR": ["sop:*", "attachment:*", "pfc:read", "process:read"],
    "REVIEWER_APPROVER": ["approval:*", "revision:read", "impact:read"],
    "OPERATOR": ["sop:read", "kpi:write", "abnormality:write", "cadence:read"],
}

def has_permission(role: str, required: str) -> bool:
    perms = PERMISSION_MAP.get(role, [])
    if "*" in perms: return True
    if required in perms: return True
    # Check wildcard namespace: "sop:*" covers "sop:write"
    ns = required.split(":")[0]
    return f"{ns}:*" in perms

class UserContext(BaseModel):
    user_id: UUID
    tenant_id: UUID
    role: UserRole
    permissions: list[str]
    position_id: Optional[UUID] = None
    correlation_id: Optional[str] = None

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    request: Request = None
) -> UserContext:
    if not token:
        raise HTTPException(401, "Not authenticated")
    payload = decode_access_token(token)
    ctx = UserContext(
        user_id=payload["sub"],
        tenant_id=payload["tenant_id"],
        role=payload["role"],
        permissions=payload.get("permissions", []),
        position_id=payload.get("position_id"),
        correlation_id=getattr(request.state, "correlation_id", None) if request else None
    )
    return ctx

def require_permission(permission: str):
    async def checker(user: UserContext = Depends(get_current_user)) -> UserContext:
        if not has_permission(user.role, permission):
            raise HTTPException(403, f"Permission denied: {permission} required")
        return user
    return checker

def require_role(*roles: UserRole):
    async def checker(user: UserContext = Depends(get_current_user)) -> UserContext:
        if user.role not in roles:
            raise HTTPException(403, f"Role required: {[r.value for r in roles]}")
        return user
    return checker
"""
```

### 4.7 shared/dwm_shared/events/publisher.py — Domain Events
```python
"""
Generate lightweight event publisher that writes to domain_events table.
This is the swap point — later replace with Kafka/RabbitMQ by changing
this module without touching any service code.

class DomainEvent(BaseModel):
    event_id: UUID = Field(default_factory=uuid4)
    event_type: str
    schema_version: str = "1.0"
    occurred_at: datetime = Field(default_factory=datetime.utcnow)
    tenant_id: UUID
    correlation_id: Optional[UUID] = None
    actor_id: Optional[UUID] = None
    producer_service: str
    aggregate_type: str
    aggregate_id: UUID
    payload: dict

async def publish_event(
    session: AsyncSession,
    event: DomainEvent
) -> None:
    # Writes event to domain_events table within the same transaction
    # The event is durable before the transaction commits
    # Background worker reads domain_events and routes to consumers
    # This pattern is called "Outbox Pattern" — guarantees no lost events
    await session.execute(
        insert(DomainEventOutbox).values(
            event_id=event.event_id,
            event_type=event.event_type,
            tenant_id=event.tenant_id,
            payload=event.model_dump(),
            status="PENDING",
            created_at=datetime.utcnow()
        )
    )

# domain_events_outbox table:
# event_id UUID PK, event_type TEXT, tenant_id UUID,
# payload JSONB, status TEXT(PENDING/DELIVERED/FAILED),
# created_at TIMESTAMPTZ, delivered_at TIMESTAMPTZ nullable

# Background dispatcher (runs as separate async task in each service):
# Polls domain_events_outbox WHERE status=PENDING
# Routes to registered in-process handlers
# Updates status=DELIVERED or FAILED
# Retry 3 times with 5s/30s/120s backoff before marking FAILED
"""
```

### 4.8 shared/dwm_shared/utils/exceptions.py — Custom Exceptions
```python
"""
Generate all custom exception classes:

class DWMException(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code; self.message = message; self.status_code = status_code

class VersionConflictError(DWMException):
    def __init__(self, expected: int, actual: int):
        super().__init__(
            "VERSION_CONFLICT",
            f"Version conflict: expected {expected}, got {actual}. Refresh and retry.",
            409
        )

class OwnershipGapError(DWMException):
    def __init__(self, position_id: str, context: dict):
        super().__init__(
            "OWNERSHIP_GAP",
            f"No active assignment found for position {position_id} with context {context}",
            422
        )

class AmbiguousOwnershipError(DWMException):
    def __init__(self, position_id: str, candidates: list):
        super().__init__("AMBIGUOUS_ASSIGNMENT",
            f"Multiple active assignments for {position_id}. Set primary_flag=True on one.", 422)

class ValidationError(DWMException):
    def __init__(self, errors: list[dict]):
        super().__init__("VALIDATION_FAILED", "Validation failed", 422)
        self.errors = errors

class ActivationBlockedError(DWMException):
    def __init__(self, blocking_count: int):
        super().__init__("ACTIVATION_BLOCKED",
            f"{blocking_count} blocking impact(s) must be resolved before activation.", 422)

class NotFoundError(DWMException):
    def __init__(self, entity: str, id: str):
        super().__init__("NOT_FOUND", f"{entity} with id {id} not found.", 404)

# FastAPI exception handler (register in every service main.py):
async def dwm_exception_handler(request: Request, exc: DWMException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=ApiResponse.fail([ErrorDetail(
            code=exc.code, message=exc.message, severity=ErrorSeverity.ERROR
        )]).model_dump()
    )
"""
```

---

## ══════════════════════════════════════════
## SECTION 5 — ALL DATABASE MODELS
## ══════════════════════════════════════════

Generate all models in `shared/dwm_shared/models/`. Each file is a
complete SQLAlchemy 2.0 async ORM model with all columns, constraints,
relationships, and index declarations.

### models/auth.py
```python
class UserAccount(DomainModel):
    __tablename__ = "user_account"
    __table_args__ = (
        UniqueConstraint("tenant_id", "email"),
        Index("ix_user_tenant_email", "tenant_id", "email"),
        Index("ix_user_tenant_status", "tenant_id", "status"),
    )
    user_account_id: UUID PK default uuid4
    external_identity_id: str nullable
    username: str NOT NULL
    email: str NOT NULL
    password_hash: str NOT NULL
    role: str NOT NULL  # Enum: UserRole values
    position_id: UUID FK → position nullable
    status: str DEFAULT 'ACTIVE'  # ACTIVE/INACTIVE/SUSPENDED
    # Relationships: refresh_tokens

class RefreshToken(Base, TimestampMixin):
    __tablename__ = "refresh_token"
    __table_args__ = (Index("ix_refresh_token_hash", "token_hash"),)
    token_id: UUID PK default uuid4
    user_id: UUID FK → user_account ON DELETE CASCADE
    token_hash: str NOT NULL UNIQUE
    expires_at: datetime NOT NULL
    revoked: bool DEFAULT False
    revoked_at: datetime nullable
```

### models/organization.py
```python
class OrganizationUnit(DomainModel):
    __tablename__ = "organization_unit"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code"),
        CheckConstraint("parent_org_unit_id != org_unit_id"),
        Index("ix_ou_tenant_type", "tenant_id", "type"),
        Index("ix_ou_tenant_parent", "tenant_id", "parent_org_unit_id"),
        Index("ix_ou_tenant_active", "tenant_id", "active_flag"),
    )
    org_unit_id: UUID PK default uuid4
    code: str NOT NULL; name: str NOT NULL
    type: str NOT NULL  # OrgUnitType enum
    parent_org_unit_id: UUID FK self-referential nullable
    effective_from: date nullable; effective_to: date nullable
    # Relationships: children (back_populates parent), positions, heads

class OrganizationHead(Base, TenantMixin, TimestampMixin):
    __tablename__ = "organization_head"
    id: UUID PK; org_unit_id: UUID FK; person_id: UUID FK
    role_type: str; effective_from: date; effective_to: date nullable
    active_flag: bool DEFAULT True
```

### models/roles.py
```python
class Position(DomainModel):
    __tablename__ = "position"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code"),
        Index("ix_pos_tenant_org", "tenant_id", "org_unit_id"),
    )
    position_id: UUID PK; code: str NOT NULL; name: str NOT NULL
    scope_type: str  # GLOBAL_TEMPLATE | LOCAL
    org_unit_id: UUID FK → organization_unit nullable
    reports_to_position_id: UUID FK self-ref nullable
    level: int nullable
    can_own_process: bool DEFAULT False
    can_review: bool DEFAULT False
    can_approve: bool DEFAULT False
    can_audit: bool DEFAULT False

class RoleSheet(DomainModel):
    __tablename__ = "role_sheet"
    role_sheet_id: UUID PK
    level: str NOT NULL  # RoleSheetLevel enum
    parent_role_sheet_id: UUID FK self-ref nullable
    position_id: UUID FK → position nullable
    org_unit_id: UUID FK → organization_unit nullable
    purpose: str nullable
    authority_matrix_json: dict JSONB DEFAULT {}
    competency_requirements_json: list JSONB DEFAULT []
    status: str DEFAULT 'DRAFT'
    effective_from: date nullable; effective_to: date nullable
    # GIN index on authority_matrix_json
    # Children: responsibilities, process_refs, measure_refs

class RoleSheetResponsibility(Base, TenantMixin):
    __tablename__ = "role_sheet_responsibility"
    id: UUID PK; role_sheet_id: UUID FK
    responsibility_type: str  # GENERAL/PROCESS/STANDARD/MEASURE/AUDIT/TRAINING
    description: str NOT NULL; display_order: int DEFAULT 0

class RoleSheetProcessRef(Base, TenantMixin):
    __tablename__ = "role_sheet_process_ref"
    id: UUID PK; role_sheet_id: UUID FK; process_id: UUID FK
    relationship_type: str  # OWNER/PARTICIPANT/REVIEWER/APPROVER

class RoleSheetMeasureRef(Base, TenantMixin):
    __tablename__ = "role_sheet_measure_ref"
    id: UUID PK; role_sheet_id: UUID FK; measure_id: UUID FK
    reference_scope: str nullable
```

### models/assignments.py
```python
class Person(DomainModel):
    __tablename__ = "person"
    __table_args__ = (UniqueConstraint("tenant_id", "employee_code"),)
    person_id: UUID PK; employee_code: str NOT NULL; full_name: str NOT NULL
    email: str NOT NULL; employment_type: str  # EMPLOYEE/CONTRACTOR/TEMPORARY
    home_org_unit_id: UUID FK nullable; status: str DEFAULT 'ACTIVE'
    joined_on: date nullable; separated_on: date nullable

class Assignment(DomainModel):
    __tablename__ = "assignment"
    __table_args__ = (
        Index("ix_assign_tenant_position_status", "tenant_id", "position_id", "status"),
        Index("ix_assign_tenant_person", "tenant_id", "person_id"),
    )
    assignment_id: UUID PK; person_id: UUID FK; position_id: UUID FK
    assignment_type: str; primary_flag: bool DEFAULT False
    effective_from: date NOT NULL; effective_to: date nullable
    status: str DEFAULT 'ACTIVE'
    # Children: contexts

class AssignmentContext(Base, TenantMixin):
    __tablename__ = "assignment_context"
    __table_args__ = (Index("ix_actx_assignment", "assignment_id"),)
    id: UUID PK; assignment_id: UUID FK
    dimension: str NOT NULL; dimension_value: str NOT NULL

class Delegation(Base, TenantMixin, TimestampMixin):
    __tablename__ = "delegation"
    delegation_id: UUID PK
    source_person_id: UUID FK; delegate_person_id: UUID FK
    source_position_id: UUID FK; delegated_scope_json: dict JSONB
    effective_from: date; effective_to: date; status: str DEFAULT 'ACTIVE'
    created_by: UUID FK
```

### models/processes.py
```python
class Process(DomainModel):
    __tablename__ = "process"
    __table_args__ = (UniqueConstraint("tenant_id", "code"),)
    process_id: UUID PK; code: str NOT NULL; name: str NOT NULL
    description: str nullable; owner_position_id: UUID FK nullable
    parent_process_id: UUID FK self-ref nullable
    criticality: str  # HIGH/MEDIUM/LOW; status: str DEFAULT 'DRAFT'

class SubProcess(Base, TenantMixin, TimestampMixin):
    __tablename__ = "sub_process"
    id: UUID PK; process_id: UUID FK
    code: str; name: str; sequence_order: int DEFAULT 0

class ProcessParticipant(Base, TenantMixin):
    __tablename__ = "process_participant"
    id: UUID PK; process_id: UUID FK; position_id: UUID FK
    relationship_type: str  # OWNER/PARTICIPANT/REVIEWER/APPROVER

class ProcessApplicability(Base, TenantMixin):
    __tablename__ = "process_applicability"
    id: UUID PK; process_id: UUID FK
    dimension: str NOT NULL; dimension_value: str NOT NULL
```

### models/standardization.py
```python
class PFC(DomainModel):
    __tablename__ = "pfc"
    pfc_id: UUID PK; code: str NOT NULL; description: str nullable
    process_id: UUID FK; owner_position_id: UUID FK nullable
    status: str DEFAULT 'DRAFT'

class PFCNode(Base, TenantMixin, TimestampMixin):
    __tablename__ = "pfc_node"
    __table_args__ = (Index("ix_pfcnode_pfc", "pfc_id"),)
    pfc_node_id: UUID PK; pfc_id: UUID FK
    node_type: str NOT NULL  # PFCNodeType enum
    label: str NOT NULL; description: str nullable
    critical_flag: bool DEFAULT False
    responsible_position_id: UUID FK nullable
    sequence_order: int nullable; position_x: float DEFAULT 0.0; position_y: float DEFAULT 0.0

class PFCConnector(Base, TenantMixin, TimestampMixin):
    __tablename__ = "pfc_connector"
    __table_args__ = (
        Index("ix_pfcconn_pfc", "pfc_id"),
        Index("ix_pfcconn_from", "from_node_id"),
    )
    pfc_connector_id: UUID PK; pfc_id: UUID FK
    from_node_id: UUID FK; to_node_id: UUID FK
    label: str nullable; condition_expression: str nullable

class SOP(DomainModel):
    __tablename__ = "sop"
    __table_args__ = (UniqueConstraint("tenant_id", "code"),)
    sop_id: UUID PK; code: str NOT NULL; title: str NOT NULL
    process_id: UUID FK nullable; pfc_id: UUID FK nullable
    owner_position_id: UUID FK nullable; sop_type: str nullable
    language_code: str DEFAULT 'en'; criticality_flag: str nullable
    status: str DEFAULT 'DRAFT'; effective_from: date nullable; effective_to: date nullable

class SOPStep(Base, TenantMixin, TimestampMixin):
    __tablename__ = "sop_step"
    __table_args__ = (
        UniqueConstraint("sop_id", "step_sequence"),
        Index("ix_sopstep_sop", "sop_id"),
    )
    sop_step_id: UUID PK; sop_id: UUID FK ON DELETE CASCADE
    step_sequence: int NOT NULL; title: str NOT NULL; description: str nullable
    responsible_position_id: UUID FK nullable
    linked_pfc_node_id: UUID FK nullable
    input_definition: str nullable; output_definition: str nullable
    evidence_requirement: str nullable; safety_note: str nullable
    quality_note: str nullable; timing_rule: str nullable
    conditional_expression: str nullable; critical_flag: bool DEFAULT False

class StandardAttachment(Base, TenantMixin, TimestampMixin):
    __tablename__ = "standard_attachment"
    attachment_id: UUID PK; object_type: str; object_id: UUID
    file_name: str NOT NULL; storage_key: str NOT NULL
    mime_type: str nullable; file_size_bytes: int nullable
    uploaded_by: UUID FK; version_no: int DEFAULT 1

class StandardVersion(Base, TenantMixin, TimestampMixin):
    __tablename__ = "standard_version"
    __table_args__ = (
        UniqueConstraint("tenant_id", "object_type", "object_id", "version_no"),
        # GIN index on snapshot_payload_json
    )
    version_id: UUID PK; object_type: str NOT NULL; object_id: UUID NOT NULL
    version_no: int NOT NULL; snapshot_payload_json: dict JSONB NOT NULL
    status: str NOT NULL; activated_at: datetime nullable; superseded_at: datetime nullable
    created_by: UUID FK

class StandardDependencyReference(Base, TenantMixin, TimestampMixin):
    __tablename__ = "standard_dependency_reference"
    __table_args__ = (
        Index("ix_dep_source", "source_object_type", "source_object_id"),
        Index("ix_dep_target", "target_object_type", "target_object_id"),
    )
    id: UUID PK; source_object_type: str; source_object_id: UUID
    target_object_type: str; target_object_id: UUID
    dependency_type: str  # LINKED/REFERENCED/DERIVED
```

### models/measures.py
```python
class Measure(DomainModel):
    __tablename__ = "measure"
    __table_args__ = (UniqueConstraint("tenant_id", "code"),)
    measure_id: UUID PK; code: str NOT NULL; name: str NOT NULL
    measure_type: str NOT NULL  # KPI/MP/MOP/CP
    owner_position_id: UUID FK nullable; unit_of_measure: str nullable
    formula_expression: str nullable; source_type: str DEFAULT 'MANUAL'
    frequency_type: str; criticality: str nullable; status: str DEFAULT 'DRAFT'

class MeasureLink(Base, TenantMixin, TimestampMixin):
    __tablename__ = "measure_link"
    measure_link_id: UUID PK; measure_id: UUID FK
    linked_object_type: str NOT NULL; linked_object_id: UUID NOT NULL
    link_scope_type: str  # PRIMARY/SECONDARY/REFERENCE

class MeasureTarget(Base, TenantMixin, TimestampMixin):
    __tablename__ = "measure_target"
    __table_args__ = (
        CheckConstraint(
            "(lower_limit IS NULL OR target_value IS NULL OR lower_limit <= target_value) AND "
            "(upper_limit IS NULL OR target_value IS NULL OR target_value <= upper_limit)"
        ),
    )
    measure_target_id: UUID PK; measure_id: UUID FK
    target_type: str  # STANDARD/STRETCH/MINIMUM
    target_value: Decimal nullable; lower_limit: Decimal nullable
    upper_limit: Decimal nullable; amber_threshold_pct: Decimal nullable
    red_threshold_pct: Decimal nullable; effective_from: date nullable; effective_to: date nullable

class MeasureEntry(Base, TenantMixin, TimestampMixin):
    __tablename__ = "measure_entry"
    __table_args__ = (
        UniqueConstraint("tenant_id", "measure_id", "entry_date", "shift"),
        Index("ix_entry_tenant_date_rag", "tenant_id", "entry_date", "rag_status"),
    )
    entry_id: UUID PK; measure_id: UUID FK
    actual_value: Decimal NOT NULL; target_value: Decimal nullable
    variance_pct: Decimal nullable; rag_status: str nullable
    entry_date: date NOT NULL; shift: str nullable; entered_by: UUID FK
```

### models/governance.py
```python
class ApprovalRequest(Base, TenantMixin, TimestampMixin):
    __tablename__ = "approval_request"
    __table_args__ = (
        Index("ix_appreq_tenant_status", "tenant_id", "status"),
        Index("ix_appreq_object", "tenant_id", "object_type", "object_id"),
    )
    approval_request_id: UUID PK; object_type: str NOT NULL; object_id: UUID NOT NULL
    workflow_policy: str nullable; status: str DEFAULT 'PENDING_REVIEW'
    submitted_by: UUID FK; submitted_at: datetime DEFAULT now(); completed_at: datetime nullable

class ApprovalStep(Base, TenantMixin, TimestampMixin):
    __tablename__ = "approval_step"
    __table_args__ = (Index("ix_appstep_request", "approval_request_id"),)
    approval_step_id: UUID PK; approval_request_id: UUID FK
    sequence: int NOT NULL; step_type: str  # REVIEW/APPROVE/ACKNOWLEDGE
    required_position_id: UUID FK nullable; assigned_person_id: UUID FK nullable
    status: str DEFAULT 'PENDING'; decision: str nullable; comments: str nullable
    decision_at: datetime nullable

class RevisionRequest(Base, TenantMixin, TimestampMixin):
    __tablename__ = "revision_request"
    revision_request_id: UUID PK; object_type: str; object_id: UUID
    reason_type: str nullable; reason_text: str nullable
    initiated_by: UUID FK; status: str DEFAULT 'OPEN'

class ImpactAnalysis(Base, TenantMixin, TimestampMixin):
    __tablename__ = "impact_analysis"
    impact_analysis_id: UUID PK; source_object_type: str; source_object_id: UUID
    highest_severity: str nullable; status: str DEFAULT 'GENERATED'

class ImpactAnalysisItem(Base, TenantMixin):
    __tablename__ = "impact_analysis_item"
    id: UUID PK; impact_analysis_id: UUID FK
    target_object_type: str; target_object_id: UUID
    severity: str; action_required: str nullable; blocking_flag: bool DEFAULT False
```

### models/operations.py
```python
class Abnormality(DomainModel):
    __tablename__ = "abnormality"
    __table_args__ = (
        Index("ix_abn_tenant_stage", "tenant_id", "stage"),
        Index("ix_abn_tenant_severity", "tenant_id", "severity"),
    )
    abnormality_id: UUID PK; title: str NOT NULL; description: str nullable
    department_id: UUID FK nullable; raised_by: UUID FK
    stage: str DEFAULT 'RAISED'; severity: str  # CRITICAL/HIGH/MEDIUM/LOW
    rca_method: str nullable  # FIVE_WHY/FISHBONE
    rca_data_json: dict JSONB nullable; ai_classification_json: dict JSONB nullable
    linked_sop_id: UUID FK nullable; closed_at: datetime nullable

class CorrectiveAction(Base, TenantMixin, TimestampMixin):
    __tablename__ = "corrective_action"
    __table_args__ = (Index("ix_ca_abnormality", "abnormality_id"),)
    action_id: UUID PK; abnormality_id: UUID FK
    title: str NOT NULL; description: str nullable; assigned_to: UUID FK nullable
    due_date: date nullable; status: str DEFAULT 'OPEN'
    completed_at: datetime nullable; verified_at: datetime nullable

class PDCACycle(DomainModel):
    __tablename__ = "pdca_cycle"
    pdca_id: UUID PK; title: str NOT NULL
    plan_description: str nullable; do_description: str nullable
    check_description: str nullable; act_description: str nullable
    linked_abnormality_id: UUID FK nullable
    status: str DEFAULT 'PLAN'; owner_id: UUID FK nullable

class CadenceMeeting(Base, TenantMixin, TimestampMixin):
    __tablename__ = "cadence_meeting"
    meeting_id: UUID PK; meeting_date: date NOT NULL; shift: str nullable
    site_id: UUID FK nullable; department_id: UUID FK nullable
    meeting_type: str DEFAULT 'DMC'  # DMC/FACILITIES/HR
    status: str DEFAULT 'IN_PROGRESS'
    started_by: UUID FK; started_at: datetime DEFAULT now()
    closed_at: datetime nullable; duration_minutes: int nullable; notes: str nullable

class MeetingSignoff(Base, TenantMixin, TimestampMixin):
    __tablename__ = "meeting_signoff"
    id: UUID PK; meeting_id: UUID FK; position_id: UUID FK
    person_id: UUID FK nullable; signed_at: datetime nullable; is_required: bool DEFAULT True

class MeetingAction(Base, TenantMixin, TimestampMixin):
    __tablename__ = "meeting_action"
    id: UUID PK; meeting_id: UUID FK
    description: str NOT NULL; assigned_to: UUID FK nullable
    due_date: date nullable; status: str DEFAULT 'OPEN'
```

### models/configuration.py
```python
class TenantConfiguration(Base, TenantMixin, TimestampMixin):
    __tablename__ = "tenant_configuration"
    __table_args__ = (UniqueConstraint("tenant_id", "module", "config_key"),)
    config_id: UUID PK; module: str NOT NULL; config_key: str NOT NULL
    config_value_json: dict JSONB NOT NULL; updated_by: UUID FK nullable

class ContextDimensionConfig(Base, TenantMixin, TimestampMixin):
    __tablename__ = "context_dimension_configuration"
    id: UUID PK; dimension_name: str NOT NULL
    enabled_flag: bool DEFAULT True; required_flag: bool DEFAULT False
    display_order: int DEFAULT 0; validation_rule_json: dict JSONB nullable

class AuditEvent(Base, TenantMixin):
    __tablename__ = "audit_event"
    __table_args__ = (
        Index("ix_audit_tenant_aggregate", "tenant_id", "aggregate_type", "aggregate_id"),
        Index("ix_audit_tenant_occurred", "tenant_id", "occurred_at"),
    )
    audit_event_id: UUID PK; event_type: str NOT NULL
    aggregate_type: str NOT NULL; aggregate_id: UUID NOT NULL
    actor_id: UUID nullable; correlation_id: UUID nullable; payload_json: dict JSONB
    occurred_at: datetime DEFAULT now()

class NotificationQueue(Base, TenantMixin, TimestampMixin):
    __tablename__ = "notification_queue"
    __table_args__ = (
        Index("ix_notif_tenant_person_status", "tenant_id", "target_person_id", "status"),
    )
    notification_id: UUID PK; type: str NOT NULL
    target_person_id: UUID FK nullable; channel: str DEFAULT 'IN_APP'
    title: str NOT NULL; body: str nullable; payload_json: dict JSONB
    status: str DEFAULT 'QUEUED'; read_at: datetime nullable

class DomainEventOutbox(Base, TenantMixin):
    __tablename__ = "domain_event_outbox"
    __table_args__ = (Index("ix_outbox_status_created", "status", "created_at"),)
    event_id: UUID PK; event_type: str NOT NULL
    payload: dict JSONB NOT NULL; status: str DEFAULT 'PENDING'
    created_at: datetime DEFAULT now(); delivered_at: datetime nullable
    retry_count: int DEFAULT 0; last_error: str nullable

class ProcessedEvent(Base, TenantMixin):
    __tablename__ = "processed_event"
    __table_args__ = (UniqueConstraint("tenant_id", "event_id", "consumer_name"),)
    id: UUID PK; event_id: UUID NOT NULL; consumer_name: str NOT NULL
    processed_at: datetime DEFAULT now()
```

---

## ══════════════════════════════════════════
## SECTION 6 — SERVICE TEMPLATE PATTERN
## ══════════════════════════════════════════

Every module in every service follows this exact 4-file pattern.

### main.py pattern (every service)
```python
"""
Generate complete main.py for each service:

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import structlog, asyncio

from dwm_shared.utils.exceptions import DWMException
from dwm_shared.schemas.common import ApiResponse, ErrorDetail

logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Configure structlog with JSON format + service_name bound
    structlog.configure(processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ])
    logger.info("service_starting", service=SERVICE_NAME, version="1.0.0")
    yield
    logger.info("service_stopping")

app = FastAPI(title=f"DWM {SERVICE_NAME}", version="1.0.0", lifespan=lifespan)

# Exception handlers
@app.exception_handler(DWMException)
async def dwm_handler(request: Request, exc: DWMException):
    return JSONResponse(status_code=exc.status_code,
        content=ApiResponse.fail([ErrorDetail(code=exc.code, message=exc.message)]).model_dump())

@app.exception_handler(Exception)
async def generic_handler(request: Request, exc: Exception):
    logger.error("unhandled_exception", error=str(exc))
    return JSONResponse(status_code=500,
        content=ApiResponse.fail([ErrorDetail(code="INTERNAL_ERROR",
            message="Internal server error")]).model_dump())

# Correlation ID middleware
@app.middleware("http")
async def correlation_middleware(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid4()))
    request.state.correlation_id = correlation_id
    structlog.contextvars.bind_contextvars(correlation_id=correlation_id)
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    return response

# Include all module routers with /api/v1 prefix
app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
# ... etc

@app.get("/health")
async def health():
    return {"status": "healthy", "service": SERVICE_NAME, "version": "1.0.0",
            "timestamp": datetime.utcnow().isoformat()}
"""
```

### repository.py pattern (base class)
```python
"""
Generate this BaseRepository class that all repositories inherit:

class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T], session: AsyncSession):
        self.model = model
        self.session = session

    async def get_by_id(
        self, id: UUID, tenant_id: UUID, load_relations: list[str] = None
    ) -> T | None:
        query = select(self.model).where(
            self.model.id == id,  # uses PK column name
            self.model.tenant_id == tenant_id,
            self.model.active_flag == True
        )
        if load_relations:
            for rel in load_relations:
                query = query.options(selectinload(getattr(self.model, rel)))
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def list(
        self,
        tenant_id: UUID,
        filters: dict = None,
        page: int = 1,
        page_size: int = 20,
        order_by: str = "created_at",
        order_desc: bool = True
    ) -> tuple[list[T], int]:
        base_query = select(self.model).where(
            self.model.tenant_id == tenant_id,
            self.model.active_flag == True
        )
        if filters:
            for key, value in filters.items():
                if value is not None:
                    base_query = base_query.where(getattr(self.model, key) == value)
        # Count
        count_query = select(func.count()).select_from(base_query.subquery())
        total = await self.session.scalar(count_query)
        # Paginate
        order_col = getattr(self.model, order_by)
        if order_desc:
            base_query = base_query.order_by(order_col.desc())
        else:
            base_query = base_query.order_by(order_col.asc())
        base_query = base_query.offset((page - 1) * page_size).limit(page_size)
        result = await self.session.execute(base_query)
        return result.scalars().all(), total

    async def create(self, tenant_id: UUID, data: dict) -> T:
        obj = self.model(tenant_id=tenant_id, **data)
        self.session.add(obj)
        await self.session.flush()  # get ID without committing
        await self.session.refresh(obj)
        return obj

    async def update(
        self, id: UUID, tenant_id: UUID, data: dict, expected_version: int
    ) -> T:
        obj = await self.get_by_id(id, tenant_id)
        if not obj:
            raise NotFoundError(self.model.__tablename__, str(id))
        if obj.version_no != expected_version:
            raise VersionConflictError(expected_version, obj.version_no)
        for key, value in data.items():
            setattr(obj, key, value)
        obj.version_no += 1
        obj.updated_at = datetime.utcnow()
        await self.session.flush()
        await self.session.refresh(obj)
        return obj

    async def soft_delete(self, id: UUID, tenant_id: UUID) -> None:
        obj = await self.get_by_id(id, tenant_id)
        if not obj:
            raise NotFoundError(self.model.__tablename__, str(id))
        obj.active_flag = False
        obj.updated_at = datetime.utcnow()
        await self.session.flush()
"""
```

### service.py pattern
```python
"""
Every service.py follows this pattern:
- Takes repository + optional HTTP clients as constructor params
- All business logic + validation in service layer
- Events published via publish_event() within the same DB transaction
- Audit events emitted via emit_audit() after each mutation
- Returns typed Pydantic response schemas (not ORM models)

Example:
class SOPService:
    def __init__(
        self,
        sop_repo: SOPRepository,
        core_client: CoreServiceClient,   # verify positions
        governance_client: GovernanceClient  # submit approval
    ):
        self.sop_repo = sop_repo
        self.core_client = core_client
        self.governance_client = governance_client

    async def create_sop(
        self, db: AsyncSession, tenant_id: UUID, actor_id: UUID, data: SOPCreateRequest
    ) -> SOPResponse:
        # 1. Validate owner position exists (HTTP call to core-service)
        if data.owner_position_id:
            pos = await self.core_client.get_position(data.owner_position_id, tenant_id)
            if not pos:
                raise NotFoundError("Position", str(data.owner_position_id))
        # 2. Create SOP
        sop = await self.sop_repo.create(tenant_id, data.model_dump())
        # 3. Publish domain event (in same transaction)
        await publish_event(db, DomainEvent(
            event_type=EventType.SOP_CREATED,
            tenant_id=tenant_id, actor_id=actor_id,
            producer_service="standards-service",
            aggregate_type="SOP", aggregate_id=sop.sop_id,
            payload={"sop_id": str(sop.sop_id), "code": sop.code, "title": sop.title}
        ))
        # 4. Emit audit
        await emit_audit(db, "SOP_CREATED", "SOP", sop.sop_id, actor_id, tenant_id,
                         new_value=data.model_dump())
        # 5. Commit happens in router (not in service)
        return SOPResponse.model_validate(sop)
"""
```

### router.py pattern
```python
"""
Every router.py follows this pattern:
- Depends on get_db (transaction per request)
- Depends on get_current_user or require_permission
- Instantiates repo + service in each endpoint (or via dependency injection)
- Commits transaction on success, auto-rollback on exception
- Returns ApiResponse[Schema]

Example:
router = APIRouter()

@router.post(
    "/",
    response_model=ApiResponse[SOPResponse],
    status_code=201,
    summary="Create a new SOP",
    description="Creates a draft SOP linked to a process and PFC."
)
async def create_sop(
    data: SOPCreateRequest,
    db: AsyncSession = Depends(get_db),
    user: UserContext = Depends(require_permission("sop:write"))
) -> ApiResponse[SOPResponse]:
    svc = SOPService(SOPRepository(db), CoreServiceClient(), GovernanceClient())
    sop = await svc.create_sop(db, user.tenant_id, user.user_id, data)
    await db.commit()
    return ApiResponse.ok(sop, request_id=str(uuid4()))
"""
```

---

## ══════════════════════════════════════════
## SECTION 7 — ALL API ENDPOINTS
## ══════════════════════════════════════════

### CORE SERVICE — /api/v1/auth
```
POST /login
  Body: OAuth2PasswordRequestForm (email + password)
  Returns: { access_token, refresh_token, token_type, expires_in, user: {...} }
  Logic:
    1. Load user by email + tenant_id
    2. verify_password(plain, hash) using passlib
    3. Check status == ACTIVE
    4. create_access_token() + create_refresh_token()
    5. Store token_hash in refresh_token table
    6. emit_audit("USER_LOGIN")
    7. Return tokens

POST /refresh
  Body: { refresh_token: str }
  Returns: { access_token, expires_in }

POST /logout
  Auth: Bearer required
  Logic: Find refresh_token by hash, set revoked=True
  Returns: { success: true }

GET  /me
  Auth: Bearer required
  Returns: UserProfile (user + position + role)

POST /change-password
  Auth: Bearer required
  Body: { current_password, new_password }
  Validates: current password correct, new password >= 8 chars
```

### CORE SERVICE — /api/v1/organization
```
GET    /tree?active_only=true
       Returns: nested hierarchy. Cached 5min in Redis by tenant_id.

GET    /units?type=&status=&parent_id=&search=&page=&page_size=
POST   /units
       Validates:
         - code unique in tenant
         - type hierarchy valid (PLANT only under SITE, etc.)
         - no circular reference
       Publishes: ORG_UNIT_CREATED event
       Returns: 201 OrganizationUnitResponse

GET    /units/{id}
PUT    /units/{id}
       Body includes version_no for optimistic concurrency
       Publishes: ORG_UNIT_UPDATED event

POST   /units/{id}/deactivate
       Query param: confirmed=false (returns impact counts) / confirmed=true (deactivates)
       Impact check: count active positions, active assignments referencing this unit
       Publishes: ORG_UNIT_DEACTIVATED

POST   /units/{id}/heads
       Body: { person_id, role_type, effective_from, effective_to }
DELETE /units/{id}/heads/{head_id}
```

### CORE SERVICE — /api/v1/positions
```
GET    /?org_unit_id=&scope_type=&active_only=true&search=&page=&page_size=
POST   /
       Validates: code unique, org_unit exists, reports_to valid, no circular reporting
       Publishes: POSITION_CREATED event

GET    /{id}
PUT    /{id}
DELETE /{id}  ← soft delete (deactivates)

GET    /{id}/effective-profile?context={}
       Composes role profile from all 4 levels using RoleSheetComposer
       Returns: EffectiveRoleProfile { responsibilities[], authority_matrix, process_refs[], measure_refs[] }

GET    /resolve-owner?position_id={}&context={}&date={}
       THE CRITICAL ENDPOINT. Implements full resolveEffectiveOwner algorithm.
       Returns: OwnershipResolutionResult
```

### CORE SERVICE — /api/v1/role-sheets
```
GET    /?level=&status=&position_id=&org_unit_id=&page=&page_size=
POST   /
       Validates: level+position_id consistency, parent level N-1, no version overlap
       Returns: 201 RoleSheetResponse

GET    /{id}
PUT    /{id}
POST   /{id}/submit
POST   /{id}/responsibilities
DELETE /{id}/responsibilities/{resp_id}
POST   /{id}/process-refs
POST   /{id}/measure-refs
```

### CORE SERVICE — /api/v1/people
```
GET    /?search=&employment_type=&status=&page=&page_size=
POST   /
GET    /{id}
PUT    /{id}
GET    /{id}/assignments
GET    /{id}/delegations
```

### CORE SERVICE — /api/v1/assignments
```
GET    /?person_id=&position_id=&status=&page=&page_size=
POST   /
       Validates: person+position active, context dims enabled per tenant config,
                  overlap policy (warn or block), primary_flag demotion
       Publishes: ASSIGNMENT_ACTIVATED event

GET    /{id}
PUT    /{id}
POST   /{id}/deactivate
       Publishes: ASSIGNMENT_DEACTIVATED
       Triggers ownership gap check → OWNERSHIP_GAP_DETECTED if needed

POST   /{id}/overlays
DELETE /{id}/overlays/{overlay_id}
POST   /delegations
GET    /delegations?person_id=&position_id=&status=
```

### CORE SERVICE — /api/v1/config
```
GET    /tenant
       Returns full resolved config (context dims + governance policies)
       Cached 60s in Redis

PUT    /tenant
       Requires PLATFORM_ADMIN. Clears cache.

GET    /dimensions
PUT    /dimensions/{dimension_name}
```

---

### STANDARDS SERVICE — /api/v1/processes
```
GET    /?criticality=&status=&owner_position_id=&search=&page=&page_size=
POST   /
       Validates: code unique, owner_position has can_own_process=True
       (HTTP call to core-service to verify position)
       Publishes: PROCESS_CREATED

GET    /{id}
PUT    /{id}
POST   /{id}/submit
POST   /{id}/participants
DELETE /{id}/participants/{id}
GET    /{id}/lineage
       Returns: { process, pfcs[], sops[], measures[] }
```

### STANDARDS SERVICE — /api/v1/standardization/pfcs
```
GET    /?process_id=&status=&page=&page_size=
POST   /
       Validates: process active, owner_position active

GET    /{id}
PUT    /{id}  ← header fields only
PUT    /{id}/canvas
       Body: { nodes: PFCNode[], connectors: PFCConnector[] }
       Atomically upserts/deletes nodes + connectors
       Returns updated PFC with all nodes

POST   /{id}/validate
       Runs PFCValidator (5 rules). Returns ValidationResult.

POST   /{id}/submit
       Runs validate first. Creates ApprovalRequest (REST to governance).
       Updates status → SUBMITTED.
```

### STANDARDS SERVICE — /api/v1/standardization/sops
```
GET    /?process_id=&status=&owner_position_id=&criticality=&search=&page=&page_size=
POST   /
       Validates: process active, pfc belongs to process, owner active
       Publishes: SOP_CREATED

GET    /{id}
PUT    /{id}  ← header fields
PUT    /{id}/steps
       Body: { steps: SOPStep[] }
       Validates: sequences unique+contiguous, critical steps have evidence
       Atomically upserts+deletes

POST   /{id}/submit
       Validates: owner set, ≥1 step, critical evidence
       REST call to governance: POST /governance/approvals
       Updates status → SUBMITTED
       Publishes: SOP_SUBMITTED

POST   /{id}/activate
       Validates: approval APPROVED, no ACTIVATION_BLOCKED impacts
       Creates StandardVersion snapshot (full payload JSON)
       Supersedes current EFFECTIVE version
       Publishes: STANDARD_ACTIVATED, STANDARD_SUPERSEDED

GET    /{id}/versions
GET    /{id}/diff?from_version={}&to_version={}
       Returns field-by-field diff of two version snapshots

POST   /{id}/attachments  ← multipart/form-data
GET    /attachments/{id}/download
DELETE /attachments/{id}
```

### STANDARDS SERVICE — /api/v1/measures
```
GET    /?type=&status=&owner_position_id=&search=&page=&page_size=
POST   /
       Validates: code unique, owner_position active

GET    /{id}
PUT    /{id}

POST   /{id}/links
       Validates: linked_object exists (REST call)
       Publishes: MEASURE_LINKED
DELETE /{id}/links/{link_id}

POST   /{id}/targets
       Validates: lower ≤ target ≤ upper
GET    /{id}/targets

POST   /{id}/publish
       Validates: owner set, all targets valid
       Updates status → PUBLISHED
       Publishes: MEASURE_PUBLISHED

GET    /{id}/performance?from_date=&to_date=
       Time series: actual, target, variance_pct, rag_status
```

---

### OPERATIONS SERVICE — /api/v1/kpi-entries
```
GET    /?measure_id=&entry_date=&shift=&rag_status=&page=&page_size=

POST   /bulk
       Body: { date, shift, entries: [{ measure_id, actual_value }] }
       For each entry:
         1. Fetch active MeasureTarget for measure + date
         2. Compute variance_pct = (actual - target) / target * 100
         3. Compute rag_status using RAGCalculator
         4. Upsert measure_entry (unique: tenant+measure+date+shift)
       For RED entries: publish KPI_RED_DETECTED event → triggers notification
       Returns: { saved: int, errors: [{ measure_id, error }] }

GET    /dashboard?date=&shift=&department_id=
       Returns: measures with today's entries + RAG summary
```

### OPERATIONS SERVICE — /api/v1/cadence
```
GET    /meetings?date=&site_id=&department_id=&type=&page=&page_size=
POST   /meetings
       Creates meeting with status=IN_PROGRESS

GET    /meetings/{id}
PUT    /meetings/{id}  ← update notes

POST   /meetings/{id}/signoffs/{position_id}
       Records sign-off. Validates actor matches resolved person.

POST   /meetings/{id}/close
       Validates: all RED KPIs have discussed=True (checks measure_entry.rag_status)
       Validates: all required sign-offs completed
       Sets status=CLOSED, computes duration_minutes
       Publishes: CADENCE_MEETING_CLOSED

GET    /meetings/{id}/actions
POST   /meetings/{id}/actions
PUT    /meetings/{id}/actions/{id}
POST   /meetings/{id}/actions/{id}/complete
```

### OPERATIONS SERVICE — /api/v1/abnormalities
```
GET    /?stage=&severity=&department_id=&raised_by=&page=&page_size=
POST   /
       Creates with stage=RAISED
       Async task: call ai-service to classify → update to AI_CLASSIFIED
       Publishes: ABNORMALITY_RAISED

GET    /{id}
PUT    /{id}  ← edit basic fields (only RAISED/VERIFIED stages)

POST   /{id}/advance
       Body: { target_stage, rca_data?: dict }
       Stage transition rules:
         RAISED→AI_CLASSIFIED: automatic
         AI_CLASSIFIED→VERIFIED: body.confirmed=true
         VERIFIED→PENDING_RCA: sets rca_method
         PENDING_RCA→RCA_SUBMITTED: rca_data_json must be populated and valid
         RCA_SUBMITTED→ACTIONS_ASSIGNED: ≥1 corrective action must exist
         ACTIONS_ASSIGNED→ACTIONS_COMPLETED: all corrective_actions status=COMPLETED
         ACTIONS_COMPLETED→ACTIONS_VERIFIED: manual verification
         ACTIONS_VERIFIED→SOP_LINKED: linked_sop_id must be set
         SOP_LINKED→CLOSED: all above conditions met
       Publishes: ABNORMALITY_STAGE_ADVANCED

GET    /{id}/corrective-actions
POST   /{id}/corrective-actions
PUT    /{id}/corrective-actions/{id}
POST   /{id}/corrective-actions/{id}/complete
POST   /{id}/corrective-actions/{id}/verify

GET    /dashboard
       Returns: { by_stage, by_severity, avg_resolution_days, mttr_days, open_count }
```

### OPERATIONS SERVICE — /api/v1/pdca
```
GET    /?status=&owner_id=&page=&page_size=
POST   /
GET    /{id}
PUT    /{id}
POST   /{id}/advance  ← advance to next PDCA stage
```

---

### GOVERNANCE SERVICE — /api/v1/governance/approvals
```
GET    /?status=&object_type=&assigned_to=&page=&page_size=
       Includes: assigned_to filter (current user's person_id for inbox view)

POST   /
       Body: { object_type, object_id, submitted_by }
       1. Validate object in submittable state (REST to relevant service)
       2. Load workflow policy from config-service
       3. Create ApprovalRequest
       4. Create ApprovalStep records per policy
       5. For each step: resolve assigned_person via core-service ownership resolution
       6. Set first step status=ACTIVE
       7. Publishes: APPROVAL_REQUESTED → triggers notification

GET    /{id}
GET    /{id}/steps

POST   /{id}/steps/{step_id}/decide
       Body: { actor_id, decision: APPROVE|REJECT|REQUEST_CHANGES, comments }
       1. Validate actor == assigned_person for this step
       2. Record decision + decision_at
       3. Set step status=COMPLETED
       4. If REJECT:
          - Skip all remaining steps
          - Set request status=REJECTED
          - REST call to object service to set status=REWORK
          - Publishes: APPROVAL_REJECTED → notification to submitter
       5. If APPROVE + more steps:
          - Activate next step
          - Notify next reviewer
          - Publishes: APPROVAL_STEP_ADVANCED
       6. If APPROVE + final step:
          - Set request status=APPROVED
          - REST call to object service to activate
          - Publishes: APPROVAL_COMPLETED

POST   /{id}/withdraw
       Submitter only. Sets WITHDRAWN. Notifies reviewers.
```

### GOVERNANCE SERVICE — /api/v1/governance/revisions
```
GET    /?status=&object_type=&page=&page_size=

POST   /
       Body: { object_type, object_id, reason_type, reason_text, initiated_by }
       1. Validate object is EFFECTIVE/APPROVED
       2. Validate no open revision exists for this object
       3. REST call to object service to clone version (version_no + 1) as DRAFT
       4. Create RevisionRequest
       5. Async: run impact analysis
       6. Publishes: REVISION_DRAFT_CREATED

GET    /{id}
POST   /{id}/close
```

### GOVERNANCE SERVICE — /api/v1/governance/impact
```
POST   /analyze
       Body: { object_type, object_id }
       Runs full runImpactAnalysis algorithm:
       1. Load standard_dependency_reference records for object
       2. For each dep: evaluate_severity()
          PROCESS→PFC: REVIEW_REQUIRED
          PFC→SOP: REVIEW_REQUIRED
          SOP→SOP_STEP: REVIEW_REQUIRED
          SOP_STEP→MEASURE: APPROVAL_REQUIRED
          SOP→MEASURE: APPROVAL_REQUIRED
          POSITION→PROCESS: APPROVAL_REQUIRED
          default: INFORMATIONAL
       3. Track highest_severity
       4. Store ImpactAnalysis + items
       5. Publishes: IMPACT_ANALYSIS_GENERATED

GET    /{impact_id}
POST   /{impact_id}/close
```

### GOVERNANCE SERVICE — /api/v1/audit
```
GET    /events?object_type=&object_id=&actor_id=&event_type=&from_date=&to_date=&page=&page_size=
GET    /failed-events?page=&page_size=
POST   /failed-events/{id}/replay
POST   /events  ← internal endpoint for other services to write audit events
```

### GOVERNANCE SERVICE — /api/v1/notifications
```
GET    /?status=READ|UNREAD&page=&page_size=
       Filters by current user's resolved person_id

PUT    /{id}/read
PUT    /read-all
```

---

## ══════════════════════════════════════════
## SECTION 8 — CRITICAL ALGORITHM IMPLEMENTATIONS
## ══════════════════════════════════════════

### 8.1 Ownership Resolver
File: `services/core/modules/assignments/ownership_resolver.py`

```python
from dataclasses import dataclass
from datetime import date
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from dwm_shared.models.assignments import Assignment, AssignmentContext, Person
from dwm_shared.schemas.enums import EventType
from dwm_shared.events.publisher import publish_event, DomainEvent

@dataclass
class ResolvedOwner:
    status: str  # RESOLVED | OWNERSHIP_GAP | AMBIGUOUS
    person: Optional[dict] = None
    assignment: Optional[dict] = None
    candidates: Optional[list] = None
    gap_reason: Optional[str] = None

async def resolve_effective_owner(
    db: AsyncSession,
    tenant_id: UUID,
    position_id: UUID,
    context: dict[str, str],
    evaluation_date: date = None,
    publish_gap_events: bool = True
) -> ResolvedOwner:
    if evaluation_date is None:
        evaluation_date = date.today()

    # Step 1: Load all active assignments for this position
    query = (
        select(Assignment)
        .where(
            Assignment.tenant_id == tenant_id,
            Assignment.position_id == position_id,
            Assignment.status == "ACTIVE",
            Assignment.active_flag == True,
            Assignment.effective_from <= evaluation_date,
        )
        .where(
            (Assignment.effective_to == None) |
            (Assignment.effective_to >= evaluation_date)
        )
    )
    result = await db.execute(query)
    assignments = result.scalars().all()

    # Step 2: No assignments at all
    if not assignments:
        if publish_gap_events:
            await _publish_gap(db, tenant_id, position_id, context,
                               "no_active_assignment")
        return ResolvedOwner(
            status="OWNERSHIP_GAP",
            gap_reason="No active assignment found for this position"
        )

    # Step 3: Load contexts for each assignment
    assignment_ids = [a.assignment_id for a in assignments]
    ctx_result = await db.execute(
        select(AssignmentContext)
        .where(AssignmentContext.assignment_id.in_(assignment_ids))
    )
    all_contexts = ctx_result.scalars().all()

    # Map assignment_id → list of (dimension, value)
    ctx_map: dict[UUID, list[tuple]] = {}
    for ac in all_contexts:
        ctx_map.setdefault(ac.assignment_id, []).append(
            (ac.dimension, ac.dimension_value)
        )

    # Step 4: Filter by context (wildcard: assignment with no dim = matches all)
    matching = [
        a for a in assignments
        if _matches_context(ctx_map.get(a.assignment_id, []), context)
    ]

    if not matching:
        if publish_gap_events:
            await _publish_gap(db, tenant_id, position_id, context,
                               "no_context_match")
        return ResolvedOwner(
            status="OWNERSHIP_GAP",
            gap_reason=f"No assignment matches context {context}"
        )

    # Step 5: Single match
    if len(matching) == 1:
        person = await _load_person(db, matching[0].person_id, tenant_id)
        return ResolvedOwner(
            status="RESOLVED",
            person=person,
            assignment={"assignment_id": str(matching[0].assignment_id),
                       "assignment_type": matching[0].assignment_type}
        )

    # Step 6: Multiple — check primary_flag
    primaries = [a for a in matching if a.primary_flag]
    if len(primaries) == 1:
        person = await _load_person(db, primaries[0].person_id, tenant_id)
        return ResolvedOwner(status="RESOLVED", person=person,
                            assignment={"assignment_id": str(primaries[0].assignment_id),
                                       "assignment_type": primaries[0].assignment_type})

    # Step 7: Ambiguous
    candidates = []
    for a in matching:
        p = await _load_person(db, a.person_id, tenant_id)
        candidates.append({"person": p, "assignment_type": a.assignment_type,
                           "primary_flag": a.primary_flag})
    return ResolvedOwner(status="AMBIGUOUS", candidates=candidates)


def _matches_context(
    assignment_dims: list[tuple[str, str]],
    requested_context: dict[str, str]
) -> bool:
    """
    Wildcard rule: if assignment has no entry for a dimension,
    it matches any value for that dimension (wildcard).
    If assignment has an entry for a dimension, it must match exactly.
    """
    assign_dict = dict(assignment_dims)
    for dim_key, dim_value in requested_context.items():
        if dim_key in assign_dict:
            if assign_dict[dim_key] != dim_value:
                return False
    return True


async def _load_person(db: AsyncSession, person_id: UUID, tenant_id: UUID) -> dict:
    result = await db.execute(
        select(Person).where(Person.person_id == person_id,
                            Person.tenant_id == tenant_id)
    )
    p = result.scalar_one_or_none()
    if not p:
        return {"person_id": str(person_id), "full_name": "Unknown"}
    return {"person_id": str(p.person_id), "full_name": p.full_name,
            "email": p.email, "employee_code": p.employee_code}


async def _publish_gap(db, tenant_id, position_id, context, reason):
    await publish_event(db, DomainEvent(
        event_type=EventType.OWNERSHIP_GAP_DETECTED,
        tenant_id=tenant_id, producer_service="core-service",
        aggregate_type="Position", aggregate_id=position_id,
        payload={"position_id": str(position_id),
                "context": context, "reason": reason}
    ))
```

### 8.2 Impact Analyzer
File: `services/governance/modules/impact/analyzer.py`

```python
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from dwm_shared.models.governance import (
    ImpactAnalysis, ImpactAnalysisItem, StandardDependencyReference
)
from dwm_shared.schemas.enums import ImpactSeverity

SEVERITY_RANK = {
    "INFORMATIONAL": 1, "REVIEW_REQUIRED": 2,
    "APPROVAL_REQUIRED": 3, "ACTIVATION_BLOCKED": 4
}

DEPENDENCY_SEVERITY_MAP = {
    ("PROCESS", "PFC"):       ImpactSeverity.REVIEW_REQUIRED,
    ("PFC", "SOP"):           ImpactSeverity.REVIEW_REQUIRED,
    ("SOP", "SOP_STEP"):      ImpactSeverity.REVIEW_REQUIRED,
    ("SOP_STEP", "MEASURE"):  ImpactSeverity.APPROVAL_REQUIRED,
    ("SOP", "MEASURE"):       ImpactSeverity.APPROVAL_REQUIRED,
    ("POSITION", "PROCESS"):  ImpactSeverity.APPROVAL_REQUIRED,
    ("PROCESS", "MEASURE"):   ImpactSeverity.APPROVAL_REQUIRED,
}

async def run_impact_analysis(
    db: AsyncSession,
    tenant_id: UUID,
    source_object_type: str,
    source_object_id: UUID,
    actor_id: UUID
) -> dict:
    # Load all dependencies of this object
    result = await db.execute(
        select(StandardDependencyReference).where(
            StandardDependencyReference.tenant_id == tenant_id,
            StandardDependencyReference.source_object_type == source_object_type,
            StandardDependencyReference.source_object_id == source_object_id
        )
    )
    deps = result.scalars().all()

    items = []
    highest_severity = ImpactSeverity.INFORMATIONAL
    blocking_count = 0

    for dep in deps:
        severity = _evaluate_severity(
            dep.source_object_type, dep.target_object_type
        )
        if SEVERITY_RANK[severity] > SEVERITY_RANK[highest_severity]:
            highest_severity = severity
        is_blocking = severity == ImpactSeverity.ACTIVATION_BLOCKED
        if is_blocking:
            blocking_count += 1
        items.append({
            "target_object_type": dep.target_object_type,
            "target_object_id": dep.target_object_id,
            "severity": severity,
            "action_required": _get_action_text(severity),
            "blocking_flag": is_blocking
        })

    # Store analysis
    analysis = ImpactAnalysis(
        tenant_id=tenant_id,
        source_object_type=source_object_type,
        source_object_id=source_object_id,
        highest_severity=highest_severity,
        status="GENERATED"
    )
    db.add(analysis)
    await db.flush()

    for item in items:
        db.add(ImpactAnalysisItem(
            tenant_id=tenant_id,
            impact_analysis_id=analysis.impact_analysis_id,
            **item
        ))

    return {
        "impact_analysis_id": str(analysis.impact_analysis_id),
        "highest_severity": highest_severity,
        "blocking_count": blocking_count,
        "items": items
    }


def _evaluate_severity(
    source_type: str, target_type: str
) -> ImpactSeverity:
    key = (source_type.upper(), target_type.upper())
    return DEPENDENCY_SEVERITY_MAP.get(key, ImpactSeverity.INFORMATIONAL)


def _get_action_text(severity: ImpactSeverity) -> str:
    return {
        ImpactSeverity.INFORMATIONAL:     "No action required; for awareness only.",
        ImpactSeverity.REVIEW_REQUIRED:   "Reviewer must assess downstream impact.",
        ImpactSeverity.APPROVAL_REQUIRED: "Re-approval required before activation.",
        ImpactSeverity.ACTIVATION_BLOCKED:"Resolve this dependency before activating.",
    }[severity]
```

### 8.3 PFC Validator
File: `services/standards/modules/pfc/validator.py`

```python
from uuid import UUID
from dataclasses import dataclass, field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from dwm_shared.models.standardization import PFCNode, PFCConnector

@dataclass
class ValidationItem:
    rule: str
    message: str
    severity: str  # BLOCKING | WARNING
    node_id: str = None

@dataclass
class ValidationResult:
    valid: bool
    errors: list[ValidationItem] = field(default_factory=list)
    warnings: list[ValidationItem] = field(default_factory=list)

async def validate_pfc_structure(
    db: AsyncSession, pfc_id: UUID, tenant_id: UUID
) -> ValidationResult:
    result = ValidationResult(valid=True)

    nodes_q = await db.execute(
        select(PFCNode).where(
            PFCNode.pfc_id == pfc_id,
            PFCNode.tenant_id == tenant_id
        )
    )
    nodes = nodes_q.scalars().all()
    node_ids = {n.pfc_node_id for n in nodes}
    node_by_id = {n.pfc_node_id: n for n in nodes}

    conns_q = await db.execute(
        select(PFCConnector).where(
            PFCConnector.pfc_id == pfc_id,
            PFCConnector.tenant_id == tenant_id
        )
    )
    connectors = conns_q.scalars().all()

    # Rule 1: exactly one START
    start_nodes = [n for n in nodes if n.node_type == "START"]
    if len(start_nodes) != 1:
        result.errors.append(ValidationItem(
            "exactly_one_start",
            f"PFC must have exactly 1 START node. Found: {len(start_nodes)}.",
            "BLOCKING"
        ))

    # Rule 2: at least one END
    end_nodes = [n for n in nodes if n.node_type == "END"]
    if len(end_nodes) < 1:
        result.errors.append(ValidationItem(
            "at_least_one_end",
            "PFC must have at least 1 END node.",
            "BLOCKING"
        ))

    # Rule 3: no orphan nodes (every non-START node has incoming connector)
    nodes_with_incoming = {c.to_node_id for c in connectors}
    for node in nodes:
        if node.node_type != "START" and node.pfc_node_id not in nodes_with_incoming:
            result.errors.append(ValidationItem(
                "orphan_node",
                f"Node '{node.label}' has no incoming connector.",
                "BLOCKING",
                node_id=str(node.pfc_node_id)
            ))

    # Rule 4: all connector references are valid
    for conn in connectors:
        if conn.from_node_id not in node_ids:
            result.errors.append(ValidationItem(
                "invalid_connector_source",
                f"Connector source node {conn.from_node_id} does not exist.",
                "BLOCKING"
            ))
        if conn.to_node_id not in node_ids:
            result.errors.append(ValidationItem(
                "invalid_connector_target",
                f"Connector target node {conn.to_node_id} does not exist.",
                "BLOCKING"
            ))

    # Rule 5: DECISION nodes must have ≥ 2 outgoing connectors
    outgoing = {}
    for c in connectors:
        outgoing[c.from_node_id] = outgoing.get(c.from_node_id, 0) + 1
    for node in nodes:
        if node.node_type == "DECISION":
            count = outgoing.get(node.pfc_node_id, 0)
            if count < 2:
                result.warnings.append(ValidationItem(
                    "decision_branches",
                    f"DECISION node '{node.label}' has only {count} branch(es). Expected ≥ 2.",
                    "WARNING",
                    node_id=str(node.pfc_node_id)
                ))

    result.valid = len(result.errors) == 0
    return result
```

### 8.4 RAG Calculator
File: `services/standards/modules/measures/rag_calculator.py`

```python
from decimal import Decimal
from dwm_shared.schemas.enums import RAGStatus

def calculate_rag_status(
    actual_value: Decimal,
    target_value: Decimal,
    amber_threshold_pct: Decimal,
    red_threshold_pct: Decimal
) -> RAGStatus:
    if target_value is None or target_value == 0:
        return RAGStatus.GREEN
    variance_pct = abs((actual_value - target_value) / target_value * 100)
    if variance_pct >= red_threshold_pct:
        return RAGStatus.RED
    if variance_pct >= amber_threshold_pct:
        return RAGStatus.AMBER
    return RAGStatus.GREEN

def calculate_variance_pct(
    actual: Decimal, target: Decimal
) -> Decimal | None:
    if target is None or target == 0:
        return None
    return (actual - target) / target * Decimal("100")
```

### 8.5 Abnormality Stage Validator
File: `services/operations/modules/abnormalities/stage_validator.py`

```python
from dwm_shared.schemas.enums import AbnormalityStage
from dwm_shared.utils.exceptions import ValidationError

VALID_TRANSITIONS = {
    AbnormalityStage.RAISED:             [AbnormalityStage.AI_CLASSIFIED],
    AbnormalityStage.AI_CLASSIFIED:      [AbnormalityStage.VERIFIED],
    AbnormalityStage.VERIFIED:           [AbnormalityStage.PENDING_RCA],
    AbnormalityStage.PENDING_RCA:        [AbnormalityStage.RCA_SUBMITTED],
    AbnormalityStage.RCA_SUBMITTED:      [AbnormalityStage.ACTIONS_ASSIGNED],
    AbnormalityStage.ACTIONS_ASSIGNED:   [AbnormalityStage.ACTIONS_COMPLETED],
    AbnormalityStage.ACTIONS_COMPLETED:  [AbnormalityStage.ACTIONS_VERIFIED],
    AbnormalityStage.ACTIONS_VERIFIED:   [AbnormalityStage.SOP_LINKED],
    AbnormalityStage.SOP_LINKED:         [AbnormalityStage.CLOSED],
    AbnormalityStage.CLOSED:             []
}

async def validate_stage_transition(
    abnormality, target_stage: AbnormalityStage,
    corrective_actions: list, body: dict
) -> None:
    current = AbnormalityStage(abnormality.stage)
    if target_stage not in VALID_TRANSITIONS.get(current, []):
        raise ValidationError([{
            "code": "INVALID_STAGE_TRANSITION",
            "message": f"Cannot advance from {current} to {target_stage}. "
                      f"Valid next: {[s.value for s in VALID_TRANSITIONS[current]]}"
        }])

    errors = []

    if target_stage == AbnormalityStage.RCA_SUBMITTED:
        if not body.get("rca_data") or not body["rca_data"]:
            errors.append({"code": "RCA_DATA_REQUIRED",
                          "message": "rca_data must be provided for RCA_SUBMITTED stage."})

    if target_stage == AbnormalityStage.ACTIONS_ASSIGNED:
        if not corrective_actions:
            errors.append({"code": "ACTIONS_REQUIRED",
                          "message": "At least 1 corrective action must be created."})

    if target_stage == AbnormalityStage.ACTIONS_COMPLETED:
        incomplete = [a for a in corrective_actions if a.status != "COMPLETED"]
        if incomplete:
            errors.append({"code": "INCOMPLETE_ACTIONS",
                          "message": f"{len(incomplete)} corrective action(s) are not yet COMPLETED."})

    if target_stage == AbnormalityStage.SOP_LINKED:
        if not abnormality.linked_sop_id:
            errors.append({"code": "SOP_LINK_REQUIRED",
                          "message": "A SOP must be linked before advancing to SOP_LINKED."})

    if errors:
        raise ValidationError(errors)
```

---

## ══════════════════════════════════════════
## SECTION 9 — HTTP CLIENTS (INTER-SERVICE)
## ══════════════════════════════════════════

Every service has a `clients/` folder. Generate these client classes
using httpx.AsyncClient with connection pooling, timeout, and circuit
breaker pattern.

### Client Pattern
```python
"""
Generate this base class + service-specific clients:

class ServiceClient:
    def __init__(self, base_url: str, timeout: float = 30.0):
        self._client = httpx.AsyncClient(
            base_url=base_url,
            timeout=httpx.Timeout(connect=10.0, read=timeout),
            headers={"Content-Type": "application/json"}
        )
        self._failure_count = 0
        self._circuit_open = False
        self._circuit_open_until: datetime | None = None

    async def _request(
        self, method: str, path: str,
        token: str, tenant_id: str, correlation_id: str = None,
        **kwargs
    ) -> dict | None:
        # Circuit breaker: if 3+ failures in last 60s, skip call
        if self._circuit_open:
            if datetime.utcnow() < self._circuit_open_until:
                logger.warning("circuit_breaker_open", service=self.__class__.__name__)
                return None  # graceful degradation
            else:
                self._circuit_open = False
                self._failure_count = 0

        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "X-Tenant-ID": tenant_id,
            }
            if correlation_id:
                headers["X-Correlation-ID"] = correlation_id

            response = await self._client.request(
                method, path, headers=headers, **kwargs
            )
            response.raise_for_status()
            self._failure_count = 0
            return response.json()
        except (httpx.HTTPError, httpx.TimeoutException) as e:
            self._failure_count += 1
            if self._failure_count >= 3:
                self._circuit_open = True
                self._circuit_open_until = datetime.utcnow() + timedelta(seconds=30)
            logger.error("inter_service_call_failed",
                        service=self.__class__.__name__, error=str(e))
            return None

# Specific clients:

class CoreServiceClient(ServiceClient):
    def __init__(self):
        super().__init__(os.getenv("CORE_SERVICE_URL", "http://core-service:8001"))

    async def get_position(self, position_id: str, tenant_id: str, token: str) -> dict | None:
        return await self._request("GET", f"/api/v1/positions/{position_id}",
                                  token=token, tenant_id=tenant_id)

    async def resolve_owner(self, position_id: str, context: dict,
                           tenant_id: str, token: str) -> dict | None:
        return await self._request("GET", "/api/v1/positions/resolve-owner",
                                  params={"position_id": position_id,
                                         "context": json.dumps(context)},
                                  token=token, tenant_id=tenant_id)

    async def get_tenant_config(self, tenant_id: str, token: str) -> dict | None:
        return await self._request("GET", "/api/v1/config/tenant",
                                  token=token, tenant_id=tenant_id)

class GovernanceClient(ServiceClient):
    def __init__(self):
        super().__init__(os.getenv("GOVERNANCE_SERVICE_URL", "http://governance-service:8004"))

    async def submit_for_approval(
        self, object_type: str, object_id: str,
        submitted_by: str, tenant_id: str, token: str
    ) -> dict | None:
        return await self._request("POST", "/api/v1/governance/approvals",
                                  json={"object_type": object_type,
                                        "object_id": object_id,
                                        "submitted_by": submitted_by},
                                  token=token, tenant_id=tenant_id)

    async def get_impact_analysis(
        self, object_type: str, object_id: str, tenant_id: str, token: str
    ) -> dict | None:
        return await self._request("POST", "/api/v1/governance/impact/analyze",
                                  json={"object_type": object_type, "object_id": object_id},
                                  token=token, tenant_id=tenant_id)
"""
```

---

## ══════════════════════════════════════════
## SECTION 10 — DOCKER COMPOSE
## ══════════════════════════════════════════

```yaml
# docker-compose.yml — generate completely:
version: '3.9'

services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: dwm_platform
      POSTGRES_USER: dwm_user
      POSTGRES_PASSWORD: ${DB_PASSWORD:-dwm_dev_pass}
    ports: ["5432:5432"]
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./migrations/init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "dwm_user", "-d", "dwm_platform"]
      interval: 5s; timeout: 5s; retries: 5

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]; interval: 5s

  gateway:
    build: ./gateway
    ports: ["8000:8000"]
    environment:
      - CORE_SERVICE_URL=http://core:8001
      - STANDARDS_SERVICE_URL=http://standards:8002
      - OPERATIONS_SERVICE_URL=http://operations:8003
      - GOVERNANCE_SERVICE_URL=http://governance:8004
    env_file: .env
    depends_on:
      core: {condition: service_healthy}

  core:
    build: ./services/core
    ports: ["8001:8001"]
    environment:
      - DATABASE_URL=postgresql+asyncpg://dwm_user:${DB_PASSWORD}@postgres:5432/dwm_platform
      - REDIS_URL=redis://redis:6379/0
      - GOVERNANCE_SERVICE_URL=http://governance:8004
      - SERVICE_NAME=core-service
    env_file: .env
    depends_on:
      postgres: {condition: service_healthy}
      redis: {condition: service_healthy}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/health"]
      interval: 10s; timeout: 5s; retries: 3

  standards:
    build: ./services/standards
    ports: ["8002:8002"]
    environment:
      - DATABASE_URL=postgresql+asyncpg://dwm_user:${DB_PASSWORD}@postgres:5432/dwm_platform
      - REDIS_URL=redis://redis:6379/0
      - CORE_SERVICE_URL=http://core:8001
      - GOVERNANCE_SERVICE_URL=http://governance:8004
      - SERVICE_NAME=standards-service
    env_file: .env
    depends_on:
      postgres: {condition: service_healthy}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8002/health"]
      interval: 10s; timeout: 5s; retries: 3

  operations:
    build: ./services/operations
    ports: ["8003:8003"]
    environment:
      - DATABASE_URL=postgresql+asyncpg://dwm_user:${DB_PASSWORD}@postgres:5432/dwm_platform
      - REDIS_URL=redis://redis:6379/0
      - CORE_SERVICE_URL=http://core:8001
      - STANDARDS_SERVICE_URL=http://standards:8002
      - AI_SERVICE_URL=${AI_SERVICE_URL:-}
      - AI_PROVIDER=${AI_PROVIDER:-mock}
      - OPENAI_API_KEY=${OPENAI_API_KEY:-}
      - SERVICE_NAME=operations-service
    env_file: .env
    depends_on:
      postgres: {condition: service_healthy}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8003/health"]
      interval: 10s; timeout: 5s; retries: 3

  governance:
    build: ./services/governance
    ports: ["8004:8004"]
    environment:
      - DATABASE_URL=postgresql+asyncpg://dwm_user:${DB_PASSWORD}@postgres:5432/dwm_platform
      - REDIS_URL=redis://redis:6379/0
      - CORE_SERVICE_URL=http://core:8001
      - STANDARDS_SERVICE_URL=http://standards:8002
      - SERVICE_NAME=governance-service
    env_file: .env
    depends_on:
      postgres: {condition: service_healthy}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8004/health"]
      interval: 10s; timeout: 5s; retries: 3

volumes:
  postgres_data:
```

---

## ══════════════════════════════════════════
## SECTION 11 — ENV VARIABLES
## ══════════════════════════════════════════

```env
# .env.example — document every variable:

# ── Database ─────────────────────────────────────────────
DB_PASSWORD=dwm_dev_pass
DATABASE_URL=postgresql+asyncpg://dwm_user:dwm_dev_pass@localhost:5432/dwm_platform
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_SSL_MODE=disable           # Set 'require' for Azure PostgreSQL

# ── Auth ─────────────────────────────────────────────────
JWT_SECRET_KEY=change-this-in-production-min-32-chars
JWT_ALGORITHM=HS256
ACCESS_TOKEN_TTL=3600          # 1 hour
REFRESH_TOKEN_TTL=604800       # 7 days

# ── Redis ─────────────────────────────────────────────────
REDIS_URL=redis://localhost:6379/0
RATE_LIMIT_PER_USER=100        # requests per minute
RATE_LIMIT_PER_TENANT=1000

# ── Service URLs ──────────────────────────────────────────
CORE_SERVICE_URL=http://localhost:8001
STANDARDS_SERVICE_URL=http://localhost:8002
OPERATIONS_SERVICE_URL=http://localhost:8003
GOVERNANCE_SERVICE_URL=http://localhost:8004

# ── AI ────────────────────────────────────────────────────
AI_PROVIDER=mock               # mock | openai | anthropic | azure_openai
OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.openai.com/v1
ANTHROPIC_API_KEY=
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_DEPLOYMENT=gpt-4

# ── App ───────────────────────────────────────────────────
ENVIRONMENT=development        # development | production
LOG_LEVEL=INFO
FRONTEND_URL=http://localhost:5173
DEFAULT_TENANT_ID=00000000-0000-0000-0000-000000000001
DB_ECHO=false                  # Set true to see SQL in logs
```

---

## ══════════════════════════════════════════
## SECTION 12 — MAKEFILE
## ══════════════════════════════════════════

```makefile
# Generate complete Makefile:

.PHONY: install dev migrate seed test build up down logs health clean

install:
	pip install -e ./shared
	pip install -r gateway/requirements.txt
	for svc in services/core services/standards services/operations services/governance; do \
		pip install -r $$svc/requirements.txt; \
	done

dev:
	docker-compose up postgres redis -d
	sleep 2
	$(MAKE) migrate
	$(MAKE) seed
	# Start all 4 services + gateway with hot-reload
	uvicorn services.core.main:app --reload --port 8001 &
	uvicorn services.standards.main:app --reload --port 8002 &
	uvicorn services.operations.main:app --reload --port 8003 &
	uvicorn services.governance.main:app --reload --port 8004 &
	uvicorn gateway.main:app --reload --port 8000

migrate:
	cd migrations && alembic upgrade head

seed:
	python -m migrations.seed

test:
	pytest tests/ -v --asyncio-mode=auto --tb=short

test-unit:
	pytest tests/unit/ -v --asyncio-mode=auto

test-integration:
	docker-compose up postgres redis -d
	sleep 2
	pytest tests/integration/ -v --asyncio-mode=auto

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f --tail=50

health:
	@echo "Gateway:" && curl -s http://localhost:8000/health | python -m json.tool
	@echo "Core:" && curl -s http://localhost:8001/health | python -m json.tool
	@echo "Standards:" && curl -s http://localhost:8002/health | python -m json.tool
	@echo "Operations:" && curl -s http://localhost:8003/health | python -m json.tool
	@echo "Governance:" && curl -s http://localhost:8004/health | python -m json.tool

clean:
	docker-compose down -v
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -name "*.pyc" -delete
```

---

## ══════════════════════════════════════════
## SECTION 13 — TESTS
## ══════════════════════════════════════════

### tests/conftest.py
```python
"""
Generate complete pytest configuration with:
- pytest.ini: asyncio_mode = auto
- async_engine fixture: test database (dwm_test), applies all migrations
- db fixture: AsyncSession that rolls back after each test
- tenant_id fixture: fixed UUID for isolation
- mock_user fixtures: one per role (returns UserContext)
- auth_headers fixtures: one per role (returns {"Authorization": "Bearer {token}"})
- httpx_client fixtures: one per service using httpx.AsyncClient
- mock_ai_service fixture: returns fixed responses for all AI calls
"""
```

### Unit Tests — generate ALL test functions:

**tests/unit/test_ownership_resolver.py**: 8 tests covering all 7 algorithm branches + context wildcard logic

**tests/unit/test_impact_analyzer.py**: 6 tests covering all dependency type → severity mappings + highest severity tracking

**tests/unit/test_rag_calculator.py**: 7 tests including boundary conditions (exact threshold, zero target, negative variance)

**tests/unit/test_pfc_validator.py**: 8 tests covering all 5 validation rules + mixed error/warning scenarios

**tests/unit/test_stage_validator.py**: 10 tests covering all invalid transitions, missing RCA data, incomplete actions, missing SOP link

**tests/unit/test_workflow_resolver.py**: 5 tests covering policy resolution, reject path, final approve activation

### Integration Tests
**tests/integration/test_auth_flow.py**: login → get token → use token → logout → verify revoked

**tests/integration/test_sop_lifecycle.py**: create process → create PFC → create SOP → add steps → submit → approve → activate → verify version snapshot

**tests/integration/test_approval_flow.py**: submit approval → reviewer decides → reject → rework → resubmit → approve

**tests/integration/test_ownership_resolution.py**: create position → no assignment → gap detected → create assignment → resolved → deactivate → gap again

---

## ══════════════════════════════════════════
## FINAL NON-NEGOTIABLE RULES
## ══════════════════════════════════════════

1. **Zero stubs.** Every function body is fully implemented.

2. **Every endpoint** has complete Pydantic request validation, business logic, event publishing, audit emission, and correct response model.

3. **Every repository** automatically includes `tenant_id` in all WHERE clauses. There is no query that does not filter by tenant.

4. **Every update** checks `version_no` for optimistic concurrency. Mismatch raises `VersionConflictError(409)`.

5. **Every state-changing operation** calls `emit_audit()` as a `BackgroundTask` (non-blocking) and calls `publish_event()` within the same DB transaction.

6. **Inter-service calls** use typed `ServiceClient` classes with circuit breaker. No bare `httpx.get()` calls in business logic.

7. **All DB queries** use SQLAlchemy async ORM (`select()`, `scalars()`, etc.) — no raw SQL strings except in Alembic migrations.

8. **`docker-compose up`** must start all services healthy. **`make migrate`** must apply all migrations cleanly. **`make test`** must pass all tests.

9. **AI provider** is abstracted behind `AI_PROVIDER` env var. Setting `AI_PROVIDER=mock` makes tests fully deterministic with no external calls.

10. **Azure PostgreSQL ready**: `DB_SSL_MODE=require` activates SSL, asyncpg handles it via `connect_args`. No code changes needed for Azure vs local.
```
