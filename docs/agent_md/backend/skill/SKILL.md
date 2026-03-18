# SKILL.md — DWM Platform Backend
# Enterprise Python · FastAPI · Microservice Monorepo Standards
# Version: 1.0 | Read this file COMPLETELY before generating any backend code.

---

## ══════════════════════════════════════════════
## SECTION 0 — MANDATORY PRE-GENERATION CHECKLIST
## ══════════════════════════════════════════════

Before writing a single line of backend code, verify you have read:
1. This file (SKILL.md) — complete
2. `backend/shared/dwm_shared/schemas/enums.py` — use correct enum values
3. `backend/shared/dwm_shared/schemas/common.py` — use correct ApiResponse shape
4. `backend/shared/dwm_shared/models/` — understand existing tables before adding
5. The relevant existing module for pattern reference (router.py + service.py)

If any of those files don't exist yet, ask before proceeding.

---

## ══════════════════════════════════════════════
## SECTION 1 — PROJECT IDENTITY
## ══════════════════════════════════════════════

**Project**: SOP Flow Keeper — Daily Work Management Platform
**Architecture**: Microservice monorepo (4 services + 1 gateway + 1 shared library)
**Language**: Python 3.12
**Framework**: FastAPI 0.111+
**ORM**: SQLAlchemy 2.0 async
**Database**: PostgreSQL (Azure PostgreSQL in production) via asyncpg
**Cache**: Redis
**Auth**: JWT (HS256)
**Dependency tool**: pip with requirements.txt per service

**Service map:**
- `gateway/` — port 8000 — reverse proxy + auth + rate limiting
- `services/core/` — port 8001 — Auth, Org, Positions, Roles, People, Assignments, Config
- `services/standards/` — port 8002 — Processes, PFC, SOP, Measures
- `services/operations/` — port 8003 — KPI Entry, Cadence, Abnormalities, PDCA
- `services/governance/` — port 8004 — Approvals, Revisions, Impact Analysis, Audit, Notifications
- `shared/` — `dwm_shared` pip package — Models, Schemas, Auth, Events, Utils

---

## ══════════════════════════════════════════════
## SECTION 2 — ABSOLUTE RULES (NEVER VIOLATE)
## ══════════════════════════════════════════════

These rules have zero exceptions. Violating any one of them breaks the platform.

### RULE-01: No stub functions
Every function, method, and class must be fully implemented.
FORBIDDEN:
```python
def create_sop(data: SOPCreate) -> SOP:
    pass  # TODO: implement

def validate_steps():
    raise NotImplementedError
```

### RULE-02: All queries must filter by tenant_id
Every single database query must include `tenant_id` in the WHERE clause.
FORBIDDEN:
```python
result = await db.execute(select(SOP))  # MISSING tenant_id
result = await db.execute(select(SOP).where(SOP.sop_id == id))  # MISSING tenant_id
```
REQUIRED:
```python
result = await db.execute(
    select(SOP).where(SOP.sop_id == id, SOP.tenant_id == tenant_id)
)
```

### RULE-03: All responses must use ApiResponse wrapper
Every endpoint must return `ApiResponse[SomeSchema]`.
FORBIDDEN:
```python
return sop  # raw ORM object
return {"sop_id": ..., "title": ...}  # raw dict
return SOPResponse.model_validate(sop)  # unwrapped schema
```
REQUIRED:
```python
return ApiResponse.ok(SOPResponse.model_validate(sop), request_id=str(uuid4()))
```

### RULE-04: No raw SQL in service/router/repository code
All queries use SQLAlchemy ORM. Raw SQL is only allowed in Alembic migrations.
FORBIDDEN:
```python
await db.execute(text("SELECT * FROM sop WHERE tenant_id = :tid"), {"tid": tenant_id})
```
REQUIRED:
```python
await db.execute(select(SOP).where(SOP.tenant_id == tenant_id))
```

### RULE-05: Optimistic concurrency on all UPDATE operations
Every update must check version_no. Mismatch → raise VersionConflictError.
FORBIDDEN:
```python
sop.title = data.title
await db.flush()
```
REQUIRED:
```python
if sop.version_no != data.version_no:
    raise VersionConflictError(expected=data.version_no, actual=sop.version_no)
sop.title = data.title
sop.version_no += 1
await db.flush()
```

### RULE-06: Transactions commit in routers, not services
Services call `await db.flush()` to get IDs without committing.
Routers call `await db.commit()` after the service returns.
FORBIDDEN (in service):
```python
await db.commit()  # Services never commit
```
REQUIRED (in router):
```python
result = await svc.create_sop(db, tenant_id, actor_id, data)
await db.commit()  # Only the router commits
return ApiResponse.ok(result)
```

### RULE-07: Audit events on every state change
Every create/update/delete/status-change must emit an audit event.
Use `BackgroundTasks` so audit doesn't block the response.
REQUIRED in every mutating router endpoint:
```python
background_tasks.add_task(
    emit_audit,
    db=db,
    event_type="SOP_CREATED",
    aggregate_type="SOP",
    aggregate_id=result.sop_id,
    actor_id=user.user_id,
    tenant_id=user.tenant_id,
    new_value=data.model_dump()
)
```

### RULE-08: Domain events published in-transaction (Outbox Pattern)
Domain events are written to `domain_event_outbox` table in the SAME
transaction as the business data write. Never publish outside the transaction.
REQUIRED:
```python
# Inside service method, before flush:
await publish_event(db, DomainEvent(
    event_type=EventType.SOP_CREATED,
    tenant_id=tenant_id,
    aggregate_type="SOP",
    aggregate_id=sop.sop_id,
    ...
))
await db.flush()
# Router commits both the SOP insert and the event outbox insert atomically
```

### RULE-09: No cross-service database joins
Services read only their own tables. Cross-service data is fetched via HTTP
using the typed ServiceClient classes.
FORBIDDEN:
```python
# In standards-service, joining into core-service tables:
select(SOP).join(Position).join(Assignment)
```
REQUIRED:
```python
# In standards-service:
position = await core_client.get_position(sop.owner_position_id, user)
```

### RULE-10: Never hardcode tenant_id
Tenant ID always comes from the JWT via `user.tenant_id`. Never hardcode it.
FORBIDDEN:
```python
tenant_id = "00000000-0000-0000-0000-000000000001"
```

---

## ══════════════════════════════════════════════
## SECTION 3 — PROJECT STRUCTURE RULES
## ══════════════════════════════════════════════

### 3.1 Module Structure (every domain module)
Every domain module under `services/{service}/modules/{domain}/` must have
exactly these files:

```
{domain}/
├── __init__.py       ← empty
├── router.py         ← FastAPI APIRouter, endpoint definitions
├── schemas.py        ← Pydantic v2 request/response schemas
├── service.py        ← Business logic, validation, event publishing
└── repository.py     ← Database queries only, no business logic
```

Optional files:
```
├── validator.py      ← Complex validation logic (e.g., PFC structure validator)
├── composer.py       ← Complex composition logic (e.g., role sheet composer)
└── calculator.py     ← Computation logic (e.g., RAG calculator)
```

### 3.2 Service clients
Every service that calls another service must use a typed client:
```
services/{service}/clients/
├── core_client.py
├── governance_client.py
└── standards_client.py (if needed)
```

### 3.3 Naming conventions

| Thing | Convention | Example |
|---|---|---|
| Python files | snake_case | `ownership_resolver.py` |
| Classes | PascalCase | `SOPService`, `MeasureRepository` |
| Functions/methods | snake_case | `create_sop`, `resolve_owner` |
| FastAPI routes | kebab-case paths | `/api/v1/standardization/sops` |
| Pydantic schemas | PascalCase + suffix | `SOPCreateRequest`, `SOPResponse` |
| SQLAlchemy models | PascalCase | `SOP`, `MeasureTarget` |
| Constants | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT = 3` |
| Environment vars | UPPER_SNAKE_CASE | `DATABASE_URL`, `JWT_SECRET_KEY` |

### 3.4 Import order (follow strictly, use ruff to enforce)
```python
# 1. Standard library
import os
from datetime import datetime, date
from typing import Optional, List
from uuid import UUID, uuid4

# 2. Third-party
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

# 3. Internal shared library
from dwm_shared.db.session import get_db
from dwm_shared.auth.dependencies import get_current_user, require_permission
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.schemas.enums import StandardStatus, UserRole
from dwm_shared.models.standardization import SOP
from dwm_shared.utils.audit import emit_audit
from dwm_shared.utils.exceptions import NotFoundError, VersionConflictError

# 4. Local service imports
from .schemas import SOPCreateRequest, SOPResponse
from .service import SOPService
from .repository import SOPRepository
```

---

## ══════════════════════════════════════════════
## SECTION 4 — ROUTER STANDARDS
## ══════════════════════════════════════════════

### 4.1 Router file template
```python
from uuid import uuid4
from fastapi import APIRouter, Depends, BackgroundTasks, Query
from sqlalchemy.ext.asyncio import AsyncSession

from dwm_shared.db.session import get_db
from dwm_shared.auth.dependencies import UserContext, require_permission
from dwm_shared.schemas.common import ApiResponse, PaginatedData
from dwm_shared.utils.audit import emit_audit

from .schemas import (
    SOPCreateRequest, SOPUpdateRequest, SOPResponse, SOPListItem
)
from .service import SOPService
from .repository import SOPRepository

router = APIRouter()


@router.get(
    "/",
    response_model=ApiResponse[PaginatedData[SOPListItem]],
    summary="List SOPs",
    description="Returns paginated list of SOPs for the current tenant.",
)
async def list_sops(
    process_id: Optional[UUID] = Query(None),
    status: Optional[StandardStatus] = Query(None),
    search: Optional[str] = Query(None, max_length=100),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: UserContext = Depends(require_permission("sop:read")),
) -> ApiResponse[PaginatedData[SOPListItem]]:
    repo = SOPRepository(db)
    items, total = await repo.list(
        tenant_id=user.tenant_id,
        filters={"process_id": process_id, "status": status},
        search=search,
        page=page,
        page_size=page_size,
    )
    return ApiResponse.ok(
        PaginatedData(
            items=[SOPListItem.model_validate(i) for i in items],
            pagination={"page": page, "page_size": page_size,
                       "total": total, "total_pages": -(-total // page_size)}
        ),
        request_id=str(uuid4())
    )


@router.post(
    "/",
    response_model=ApiResponse[SOPResponse],
    status_code=201,
    summary="Create SOP",
    description="Creates a new SOP draft linked to a process.",
)
async def create_sop(
    data: SOPCreateRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    user: UserContext = Depends(require_permission("sop:write")),
) -> ApiResponse[SOPResponse]:
    svc = SOPService(SOPRepository(db), CoreServiceClient(), GovernanceClient())
    sop = await svc.create_sop(db, user.tenant_id, user.user_id, data)
    await db.commit()
    background_tasks.add_task(
        emit_audit, db=db,
        event_type="SOP_CREATED", aggregate_type="SOP",
        aggregate_id=sop.sop_id, actor_id=user.user_id,
        tenant_id=user.tenant_id, new_value=data.model_dump()
    )
    return ApiResponse.ok(sop, request_id=str(uuid4()))
```

### 4.2 Router rules summary

- Every route has `response_model=ApiResponse[SomeSchema]`
- Every route has `summary` and `description`
- Every route uses `Depends(require_permission("resource:action"))`
- GET list routes always support `page`, `page_size`, and `search` params
- POST routes return `status_code=201`
- DELETE routes return `status_code=204`
- Update (PUT/PATCH) routes require `version_no` in request body
- Every mutating route adds `emit_audit` as a `BackgroundTask`
- `await db.commit()` only in router, never in service

---

## ══════════════════════════════════════════════
## SECTION 5 — SERVICE LAYER STANDARDS
## ══════════════════════════════════════════════

### 5.1 Service class template
```python
import structlog
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from dwm_shared.events.publisher import publish_event, DomainEvent
from dwm_shared.schemas.enums import EventType, StandardStatus
from dwm_shared.utils.exceptions import (
    NotFoundError, VersionConflictError, ValidationError
)

logger = structlog.get_logger()


class SOPService:
    def __init__(
        self,
        repo: "SOPRepository",
        core_client: "CoreServiceClient",
        governance_client: "GovernanceClient",
    ):
        self.repo = repo
        self.core_client = core_client
        self.governance_client = governance_client

    async def create_sop(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        actor_id: UUID,
        data: SOPCreateRequest,
    ) -> SOPResponse:
        log = logger.bind(tenant_id=str(tenant_id), actor_id=str(actor_id))

        # 1. Validate external dependencies via HTTP clients
        if data.owner_position_id:
            position = await self.core_client.get_position(
                data.owner_position_id, tenant_id
            )
            if not position:
                raise NotFoundError("Position", str(data.owner_position_id))
            if not position.get("can_own_process"):
                raise ValidationError([{
                    "code": "POSITION_CANNOT_OWN",
                    "message": "This position does not have process ownership rights.",
                    "field": "owner_position_id"
                }])

        # 2. Business rule validation
        if data.pfc_id:
            pfc = await self.repo.get_pfc_by_id(data.pfc_id, tenant_id)
            if not pfc or pfc.process_id != data.process_id:
                raise ValidationError([{
                    "code": "PFC_PROCESS_MISMATCH",
                    "message": "PFC does not belong to the specified process.",
                    "field": "pfc_id"
                }])

        # 3. Create entity
        sop = await self.repo.create(tenant_id, data.model_dump(exclude_unset=True))

        # 4. Publish domain event (in-transaction via outbox)
        await publish_event(db, DomainEvent(
            event_type=EventType.SOP_CREATED,
            tenant_id=tenant_id,
            actor_id=actor_id,
            producer_service="standards-service",
            aggregate_type="SOP",
            aggregate_id=sop.sop_id,
            payload={
                "sop_id": str(sop.sop_id),
                "code": sop.code,
                "title": sop.title,
                "process_id": str(sop.process_id) if sop.process_id else None,
                "status": sop.status,
            }
        ))

        log.info("sop_created", sop_id=str(sop.sop_id), code=sop.code)
        # 5. Return schema (NOT ORM model)
        return SOPResponse.model_validate(sop)
```

### 5.2 Service layer rules

- Services take dependencies (repo, clients) in `__init__`
- Services NEVER import from other service modules directly
- Services call other services via `self.{name}_client.method()`
- Services always return Pydantic schemas, never ORM models
- Services log using `structlog.get_logger()` with bound context
- Services raise custom exceptions from `dwm_shared.utils.exceptions`
- Services validate business rules before touching the database
- Services call `publish_event()` BEFORE `await db.flush()`
- Services never call `await db.commit()` — router does that

---

## ══════════════════════════════════════════════
## SECTION 6 — REPOSITORY STANDARDS
## ══════════════════════════════════════════════

### 6.1 Base repository (all repos inherit this)
```python
from typing import Generic, TypeVar, Type, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, func, or_, cast, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from dwm_shared.utils.exceptions import NotFoundError, VersionConflictError

T = TypeVar("T")


class BaseRepository(Generic[T]):
    model: Type[T]

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(
        self,
        id: UUID,
        tenant_id: UUID,
        *,
        include_inactive: bool = False,
        load: list[str] = None,
    ) -> Optional[T]:
        pk_col = list(self.model.__table__.primary_key.columns)[0]
        query = select(self.model).where(
            pk_col == id,
            self.model.tenant_id == tenant_id,
        )
        if not include_inactive:
            query = query.where(self.model.active_flag == True)
        if load:
            for rel in load:
                query = query.options(selectinload(getattr(self.model, rel)))
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_id_or_raise(self, id: UUID, tenant_id: UUID, **kwargs) -> T:
        obj = await self.get_by_id(id, tenant_id, **kwargs)
        if not obj:
            raise NotFoundError(self.model.__tablename__, str(id))
        return obj

    async def list(
        self,
        tenant_id: UUID,
        *,
        filters: dict = None,
        search: str = None,
        search_columns: list[str] = None,
        page: int = 1,
        page_size: int = 20,
        order_by: str = "created_at",
        order_desc: bool = True,
    ) -> tuple[list[T], int]:
        base = select(self.model).where(
            self.model.tenant_id == tenant_id,
            self.model.active_flag == True,
        )
        if filters:
            for key, value in filters.items():
                if value is not None:
                    base = base.where(getattr(self.model, key) == value)
        if search and search_columns:
            conditions = [
                cast(getattr(self.model, col), String).ilike(f"%{search}%")
                for col in search_columns
                if hasattr(self.model, col)
            ]
            if conditions:
                base = base.where(or_(*conditions))

        total_q = select(func.count()).select_from(base.subquery())
        total = await self.db.scalar(total_q) or 0

        order_col = getattr(self.model, order_by)
        base = base.order_by(order_col.desc() if order_desc else order_col.asc())
        base = base.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(base)
        return list(result.scalars().all()), total

    async def create(self, tenant_id: UUID, data: dict) -> T:
        obj = self.model(tenant_id=tenant_id, **data)
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def update(
        self, id: UUID, tenant_id: UUID, data: dict, expected_version: int
    ) -> T:
        obj = await self.get_by_id_or_raise(id, tenant_id)
        if obj.version_no != expected_version:
            raise VersionConflictError(
                expected=expected_version, actual=obj.version_no
            )
        for key, value in data.items():
            setattr(obj, key, value)
        obj.version_no += 1
        obj.updated_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def soft_delete(self, id: UUID, tenant_id: UUID) -> None:
        obj = await self.get_by_id_or_raise(id, tenant_id)
        obj.active_flag = False
        obj.updated_at = datetime.utcnow()
        await self.db.flush()

    async def exists(self, tenant_id: UUID, **filters) -> bool:
        query = select(func.count()).select_from(self.model).where(
            self.model.tenant_id == tenant_id,
            self.model.active_flag == True,
        )
        for key, value in filters.items():
            query = query.where(getattr(self.model, key) == value)
        count = await self.db.scalar(query)
        return (count or 0) > 0
```

### 6.2 Repository rules

- Repositories ONLY contain database queries — zero business logic
- Repositories NEVER call other repositories directly (service orchestrates)
- All queries include `tenant_id` in WHERE clause — no exceptions
- All queries include `active_flag == True` unless `include_inactive=True` passed
- Use `selectinload()` for eager loading, never `lazy` in async context
- Use `flush()` not `commit()` — let the router control the transaction
- Add domain-specific query methods in the concrete repository class
- Never return raw Row objects — always return ORM model instances

---

## ══════════════════════════════════════════════
## SECTION 7 — SCHEMA (PYDANTIC) STANDARDS
## ══════════════════════════════════════════════

### 7.1 Schema naming convention
```
{Entity}CreateRequest     ← POST body
{Entity}UpdateRequest     ← PUT body (always includes version_no)
{Entity}Response          ← Full detail response
{Entity}ListItem          ← Compact item in paginated lists
{Entity}FilterParams      ← Query parameter grouping (optional)
```

### 7.2 Schema template
```python
from uuid import UUID
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator, model_validator

from dwm_shared.schemas.enums import StandardStatus, MeasureType


class SOPCreateRequest(BaseModel):
    model_config = {"str_strip_whitespace": True}

    code: str = Field(..., min_length=2, max_length=50,
                     description="Unique SOP code within tenant")
    title: str = Field(..., min_length=3, max_length=200)
    process_id: Optional[UUID] = None
    pfc_id: Optional[UUID] = None
    owner_position_id: Optional[UUID] = None
    sop_type: Optional[str] = Field(None, max_length=50)
    language_code: str = Field("en", pattern=r"^[a-z]{2}(-[a-z]{2})?$")
    criticality_flag: Optional[str] = Field(
        None, pattern="^(HIGH|MEDIUM|LOW)$"
    )
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None

    @model_validator(mode="after")
    def validate_dates(self) -> "SOPCreateRequest":
        if self.effective_from and self.effective_to:
            if self.effective_to <= self.effective_from:
                raise ValueError("effective_to must be after effective_from")
        return self


class SOPUpdateRequest(BaseModel):
    model_config = {"str_strip_whitespace": True}

    version_no: int = Field(..., ge=1,
        description="Current version number for optimistic concurrency")
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    owner_position_id: Optional[UUID] = None
    sop_type: Optional[str] = None
    criticality_flag: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None


class SOPResponse(BaseModel):
    model_config = {"from_attributes": True}

    sop_id: UUID
    tenant_id: UUID
    code: str
    title: str
    process_id: Optional[UUID]
    pfc_id: Optional[UUID]
    owner_position_id: Optional[UUID]
    sop_type: Optional[str]
    language_code: str
    criticality_flag: Optional[str]
    status: str
    version_no: int
    effective_from: Optional[date]
    effective_to: Optional[date]
    active_flag: bool
    created_at: datetime
    updated_at: datetime


class SOPListItem(BaseModel):
    model_config = {"from_attributes": True}

    sop_id: UUID
    code: str
    title: str
    status: str
    version_no: int
    criticality_flag: Optional[str]
    owner_position_id: Optional[UUID]
    updated_at: datetime
```

### 7.3 Schema rules

- Always use `model_config = {"str_strip_whitespace": True}` on request schemas
- Always use `model_config = {"from_attributes": True}` on response schemas
- `UpdateRequest` schemas ALWAYS include `version_no: int = Field(..., ge=1)`
- Use `Field(...)` with `description` on all public-facing fields
- Add `@field_validator` or `@model_validator` for cross-field validation
- `ListItem` schemas are compact — only include fields needed for list display
- Never expose `password_hash` or internal system fields in any response schema
- Use `Optional[X]` for nullable fields, not `X | None` (for consistency)

---

## ══════════════════════════════════════════════
## SECTION 8 — DATABASE MODEL STANDARDS
## ══════════════════════════════════════════════

### 8.1 Every domain table must have these columns
```python
# Inherited from DomainModel (via AuditableModel in dwm_shared):
tenant_id: UUID          # NOT NULL, indexed — multi-tenancy
active_flag: bool        # DEFAULT TRUE — soft delete
version_no: int          # DEFAULT 1 — optimistic concurrency
created_at: datetime     # server_default=func.now()
updated_at: datetime     # server_default=func.now(), onupdate=func.now()
```

### 8.2 Model template
```python
from uuid import uuid4
from sqlalchemy import String, Boolean, Integer, Date, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from dwm_shared.db.base import DomainModel


class SOP(DomainModel):
    __tablename__ = "sop"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code", name="uq_sop_tenant_code"),
        Index("ix_sop_tenant_status", "tenant_id", "status"),
        Index("ix_sop_tenant_process", "tenant_id", "process_id"),
        Index("ix_sop_tenant_owner", "tenant_id", "owner_position_id"),
        # Partial index — only active records
        Index("ix_sop_tenant_active", "tenant_id",
              postgresql_where="active_flag = true"),
    )

    sop_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    # tenant_id, active_flag, version_no, created_at, updated_at from DomainModel
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    process_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    owner_position_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="DRAFT"
    )
    # Relationships (only within same service boundary)
    steps: Mapped[list["SOPStep"]] = relationship(
        "SOPStep", back_populates="sop",
        cascade="all, delete-orphan",
        order_by="SOPStep.step_sequence"
    )
```

### 8.3 Model rules

- Every table inherits from `DomainModel` (gives tenant_id, active_flag, version_no, timestamps)
- Primary keys are always UUID with `default=uuid4`
- All unique constraints are tenant-scoped: `UNIQUE(tenant_id, code)`
- Add indexes for every column used in WHERE clauses
- Add partial indexes for `WHERE active_flag = true` on high-traffic tables
- Use `JSONB` for flexible structured data (auth matrix, config, RCA data)
- Cross-service foreign keys: NO database FK constraint (application validates instead)
- Within-service foreign keys: proper FK with `nullable=True` preferred over hard CASCADE

---

## ══════════════════════════════════════════════
## SECTION 9 — AUTHENTICATION & AUTHORIZATION
## ══════════════════════════════════════════════

### 9.1 Dependency usage in every endpoint
```python
# Read operation — any authenticated user with read permission
user: UserContext = Depends(require_permission("sop:read"))

# Write operation
user: UserContext = Depends(require_permission("sop:write"))

# Admin only
user: UserContext = Depends(require_role(UserRole.PLATFORM_ADMIN))

# Multiple roles allowed
user: UserContext = Depends(require_role(UserRole.PLATFORM_ADMIN, UserRole.ORG_ADMIN))
```

### 9.2 Permission namespace convention
```
{resource}:read      ← GET endpoints
{resource}:write     ← POST/PUT/PATCH endpoints
{resource}:delete    ← DELETE endpoints
{resource}:submit    ← Submit for approval
{resource}:approve   ← Governance decisions
{resource}:*         ← All permissions for resource
```

### 9.3 Accessing user context in service layer
Service methods receive `user: UserContext` as a parameter or receive
`tenant_id: UUID` and `actor_id: UUID` separately. Never receive the raw
JWT token in the service layer.

```python
# CORRECT — service receives typed context
async def create_sop(
    self, db: AsyncSession,
    tenant_id: UUID,
    actor_id: UUID,
    data: SOPCreateRequest
) -> SOPResponse: ...

# FORBIDDEN — service never touches JWT
async def create_sop(self, db, token: str, data): ...
```

---

## ══════════════════════════════════════════════
## SECTION 10 — ERROR HANDLING STANDARDS
## ══════════════════════════════════════════════

### 10.1 Exception hierarchy (always use these, never HTTPException directly)
```python
from dwm_shared.utils.exceptions import (
    NotFoundError,           # 404 — entity not found
    VersionConflictError,    # 409 — optimistic lock conflict
    ValidationError,         # 422 — business rule validation
    ActivationBlockedError,  # 422 — blocked by impact analysis
    OwnershipGapError,       # 422 — no owner resolved
    AmbiguousOwnershipError, # 422 — multiple owners
    ForbiddenError,          # 403 — permission denied
    ConflictError,           # 409 — duplicate / state conflict
)
```

### 10.2 ValidationError format
```python
raise ValidationError([
    {
        "code": "OWNER_REQUIRED",
        "message": "Owner position is required before submission.",
        "field": "owner_position_id",
    },
    {
        "code": "CRITICAL_STEP_NO_EVIDENCE",
        "message": "Step 3 is critical but has no evidence requirement.",
        "field": "steps[2].evidence_requirement",
    }
])
```

### 10.3 Register exception handlers in every service main.py
```python
from dwm_shared.utils.exceptions import DWMException
from dwm_shared.schemas.common import ApiResponse, ErrorDetail

@app.exception_handler(DWMException)
async def dwm_exception_handler(request: Request, exc: DWMException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ApiResponse.fail([
            ErrorDetail(code=exc.code, message=exc.message, severity="ERROR")
        ]).model_dump()
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = [
        ErrorDetail(
            code="VALIDATION_ERROR",
            message=f"{'.'.join(str(l) for l in e['loc'])}: {e['msg']}",
            field=".".join(str(l) for l in e["loc"]),
            severity="BLOCKING"
        )
        for e in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content=ApiResponse.fail(errors).model_dump()
    )

@app.exception_handler(Exception)
async def generic_handler(request: Request, exc: Exception):
    logger.error("unhandled_exception", error=str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ApiResponse.fail([
            ErrorDetail(code="INTERNAL_ERROR", message="An unexpected error occurred.")
        ]).model_dump()
    )
```

---

## ══════════════════════════════════════════════
## SECTION 11 — LOGGING STANDARDS
## ══════════════════════════════════════════════

### 11.1 Structlog configuration (in every service main.py)
```python
import structlog

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer(),  # JSON in prod, ConsoleRenderer in dev
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
)
```

### 11.2 Logging rules
```python
logger = structlog.get_logger()

# ALWAYS bind tenant_id and actor_id at start of service method
log = logger.bind(
    tenant_id=str(tenant_id),
    actor_id=str(actor_id),
    service="standards-service"
)

# Log business events at INFO
log.info("sop_created", sop_id=str(sop.sop_id), code=sop.code)
log.info("sop_submitted", sop_id=str(sop_id), approval_request_id=str(req.id))

# Log external service calls at DEBUG
log.debug("calling_core_service", endpoint="/positions/{id}", position_id=str(pos_id))

# Log warnings for recoverable issues
log.warning("ownership_gap_detected", position_id=str(pos_id), context=context)

# Log errors with exc_info
log.error("governance_call_failed", error=str(e), exc_info=True)

# FORBIDDEN — never log sensitive data
log.info("user_login", password=data.password)  # NEVER
log.info("token_issued", token=access_token)    # NEVER
```

### 11.3 Correlation ID propagation (middleware)
```python
@app.middleware("http")
async def correlation_middleware(request: Request, call_next):
    correlation_id = (
        request.headers.get("X-Correlation-ID") or str(uuid4())
    )
    request.state.correlation_id = correlation_id
    # Bind to structlog context for all logs in this request
    structlog.contextvars.bind_contextvars(
        correlation_id=correlation_id,
        request_id=str(uuid4()),
    )
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    return response
```

---

## ══════════════════════════════════════════════
## SECTION 12 — INTER-SERVICE COMMUNICATION
## ══════════════════════════════════════════════

### 12.1 ServiceClient base class
```python
import httpx
from datetime import datetime, timedelta
import structlog

logger = structlog.get_logger()


class ServiceClient:
    def __init__(self, base_url: str, timeout: float = 30.0):
        self._client = httpx.AsyncClient(
            base_url=base_url,
            timeout=httpx.Timeout(connect=5.0, read=timeout),
            limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
        )
        self._failures = 0
        self._circuit_open_until: datetime | None = None

    def _is_circuit_open(self) -> bool:
        if self._circuit_open_until and datetime.utcnow() < self._circuit_open_until:
            return True
        if self._circuit_open_until and datetime.utcnow() >= self._circuit_open_until:
            self._failures = 0
            self._circuit_open_until = None
        return False

    async def _request(
        self,
        method: str,
        path: str,
        tenant_id: str,
        token: str,
        correlation_id: str = None,
        **kwargs,
    ) -> dict | None:
        if self._is_circuit_open():
            logger.warning("circuit_breaker_open",
                          service=self.__class__.__name__, path=path)
            return None

        headers = {
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": str(tenant_id),
            "X-Correlation-ID": correlation_id or "",
            "Content-Type": "application/json",
        }
        try:
            response = await self._client.request(
                method, path, headers=headers, **kwargs
            )
            response.raise_for_status()
            self._failures = 0
            data = response.json()
            return data.get("data") if data.get("success") else None
        except (httpx.HTTPStatusError, httpx.TimeoutException,
                httpx.ConnectError) as e:
            self._failures += 1
            if self._failures >= 3:
                self._circuit_open_until = datetime.utcnow() + timedelta(seconds=30)
                logger.error("circuit_breaker_tripped",
                            service=self.__class__.__name__, failures=self._failures)
            logger.warning("service_call_failed",
                          service=self.__class__.__name__, path=path, error=str(e))
            return None
```

### 12.2 Rules for inter-service calls

- Every call goes through a `ServiceClient` subclass — no bare `httpx` in service code
- If a service call returns `None` (failure), handle gracefully — do not raise 500
- Pass `tenant_id`, `token`, and `correlation_id` on every request
- Never call your own service (core-service calling core-service) — use repo directly
- Log every failed call at WARNING level with service name and path
- Timeout: 5s connect, 30s read — never use default (infinite)

---

## ══════════════════════════════════════════════
## SECTION 13 — MIGRATION STANDARDS
## ══════════════════════════════════════════════

### 13.1 Migration file template
```python
"""Add SOP attachment table

Revision ID: 0005
Revises: 0004
Create Date: 2025-01-15 10:30:00
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "standard_attachment",
        sa.Column("attachment_id", UUID(as_uuid=True),
                  server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("object_type", sa.String(50), nullable=False),
        sa.Column("object_id", UUID(as_uuid=True), nullable=False),
        sa.Column("file_name", sa.String(255), nullable=False),
        sa.Column("storage_key", sa.String(500), nullable=False),
        sa.Column("mime_type", sa.String(100), nullable=True),
        sa.Column("file_size_bytes", sa.BigInteger, nullable=True),
        sa.Column("version_no", sa.Integer, server_default="1", nullable=False),
        sa.Column("uploaded_by", UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True),
                  server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("attachment_id"),
    )
    # Indexes
    op.create_index(
        "ix_attachment_tenant_object",
        "standard_attachment",
        ["tenant_id", "object_type", "object_id"]
    )
    op.create_index(
        "ix_attachment_tenant_created",
        "standard_attachment",
        ["tenant_id", "created_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_attachment_tenant_created")
    op.drop_index("ix_attachment_tenant_object")
    op.drop_table("standard_attachment")
```

### 13.2 Migration rules

- Every migration has a descriptive docstring
- Every migration has a working `downgrade()` function
- Never modify an existing migration file — create a new one
- Column additions must be `nullable=True` OR have a `server_default`
- Every new table must have `tenant_id`, `created_at`
- Every index must have a descriptive name: `ix_{table}_{columns}`
- RLS policies created in a separate migration file (003_rls_policies)
- Run `alembic check` before committing to verify no model drift

---

## ══════════════════════════════════════════════
## SECTION 14 — TESTING STANDARDS
## ══════════════════════════════════════════════

### 14.1 Test file structure
```
tests/
├── conftest.py            ← Fixtures: db, tenant_id, auth headers per role
├── unit/
│   ├── test_{algorithm}.py  ← Pure logic, no DB, no HTTP
│   └── ...
└── integration/
    ├── test_{flow}.py       ← Full flow with real DB
    └── ...
```

### 14.2 Unit test template
```python
import pytest
from uuid import uuid4
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

from services.standards.modules.measures.rag_calculator import calculate_rag_status
from dwm_shared.schemas.enums import RAGStatus


class TestRAGCalculator:
    def test_within_amber_returns_green(self):
        result = calculate_rag_status(
            actual_value=Decimal("98"),
            target_value=Decimal("100"),
            amber_threshold_pct=Decimal("5"),
            red_threshold_pct=Decimal("10"),
        )
        assert result == RAGStatus.GREEN

    def test_exceeds_amber_returns_amber(self):
        result = calculate_rag_status(
            actual_value=Decimal("94"),
            target_value=Decimal("100"),
            amber_threshold_pct=Decimal("5"),
            red_threshold_pct=Decimal("10"),
        )
        assert result == RAGStatus.AMBER

    def test_exceeds_red_returns_red(self):
        result = calculate_rag_status(
            actual_value=Decimal("85"),
            target_value=Decimal("100"),
            amber_threshold_pct=Decimal("5"),
            red_threshold_pct=Decimal("10"),
        )
        assert result == RAGStatus.RED

    def test_zero_target_returns_green(self):
        # Edge case: zero target means no variance calculation possible
        result = calculate_rag_status(
            actual_value=Decimal("5"),
            target_value=Decimal("0"),
            amber_threshold_pct=Decimal("5"),
            red_threshold_pct=Decimal("10"),
        )
        assert result == RAGStatus.GREEN

    def test_exact_amber_boundary_is_amber(self):
        result = calculate_rag_status(
            actual_value=Decimal("95"),
            target_value=Decimal("100"),
            amber_threshold_pct=Decimal("5"),
            red_threshold_pct=Decimal("10"),
        )
        assert result == RAGStatus.AMBER
```

### 14.3 Integration test template
```python
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_sop_lifecycle(
    async_client: AsyncClient,
    author_headers: dict,
    reviewer_headers: dict,
    seeded_process,
):
    # 1. Create SOP
    response = await async_client.post(
        "/api/v1/standardization/sops",
        json={
            "code": "SOP-TEST-001",
            "title": "Test SOP",
            "process_id": str(seeded_process.process_id),
        },
        headers=author_headers,
    )
    assert response.status_code == 201
    sop_id = response.json()["data"]["sop_id"]

    # 2. Add steps
    response = await async_client.put(
        f"/api/v1/standardization/sops/{sop_id}/steps",
        json={"steps": [
            {"step_sequence": 1, "title": "Inspect", "critical_flag": False}
        ]},
        headers=author_headers,
    )
    assert response.status_code == 200

    # 3. Submit fails without owner_position_id
    response = await async_client.post(
        f"/api/v1/standardization/sops/{sop_id}/submit",
        headers=author_headers,
    )
    assert response.status_code == 422
    error_codes = [e["code"] for e in response.json()["errors"]]
    assert "OWNER_REQUIRED" in error_codes
```

### 14.4 Testing rules

- Unit tests have zero database dependencies — mock everything
- Integration tests run against a real test PostgreSQL database
- Test database is created fresh per test session, rolled back per test
- Every critical algorithm has a unit test file: ownership_resolver, impact_analyzer, rag_calculator, pfc_validator, stage_validator
- Integration tests cover happy path AND the most important error paths
- Test function names: `test_{what}_{condition}_{expected_result}`
- Use `pytest.mark.asyncio` on all async tests
- Minimum coverage target: 80% on `services/` and `shared/` directories

---

## ══════════════════════════════════════════════
## SECTION 15 — PERFORMANCE STANDARDS
## ══════════════════════════════════════════════

### NFR targets (from spec)
| Operation | Target |
|---|---|
| Simple read endpoints | p95 < 500ms |
| Standard write endpoints | p95 < 1.5s |
| Approval inbox query | p95 < 2s |
| Ownership resolution | p95 < 300ms |

### Rules to meet these targets

1. **Use selectinload, never lazy loading in async context**
   ```python
   # REQUIRED for relationships
   query = select(SOP).options(
       selectinload(SOP.steps),
       selectinload(SOP.attachments)
   ).where(...)
   ```

2. **Index all WHERE clause columns** — every column used in filtering must have an index in the migration.

3. **Use read model projections for dashboard queries** — never aggregate in real time.

4. **Cache tenant configuration** — `config-service` results cached in Redis for 60 seconds per tenant.

5. **Use background tasks for non-critical work** — audit events, notifications, projection updates always run as `BackgroundTask`.

6. **Connection pool sizing**:
   ```python
   engine = create_async_engine(
       DATABASE_URL,
       pool_size=10,        # base connections
       max_overflow=20,     # burst connections
       pool_timeout=30,     # wait time before error
       pool_recycle=3600,   # recycle connections hourly
   )
   ```

7. **Avoid N+1 queries** — if loading a list with related data, use `selectinload` or a single JOIN query.

---

## ══════════════════════════════════════════════
## SECTION 16 — SECURITY STANDARDS
## ══════════════════════════════════════════════

1. **Never log sensitive data**: passwords, tokens, personal data, PII
2. **Parameterized queries only**: SQLAlchemy ORM handles this; raw SQL in migrations uses bound params
3. **CORS**: Only allow `FRONTEND_URL` from env var, never `*` in production
4. **Rate limiting**: 100 req/min per user, 1000 req/min per tenant via Redis
5. **JWT validation**: Every non-health endpoint validates Bearer token
6. **RLS policies**: PostgreSQL Row Level Security enforced at DB level as defense in depth
7. **Secrets via env vars**: Never hardcode secrets, connection strings, or API keys
8. **File uploads**: Validate mime type + file size + virus scan policy from config
9. **Dependency scanning**: Run `pip-audit` in CI pipeline
10. **OWASP Top 10**: No SQL injection (ORM), no XSS (JSON API), no insecure direct object references (tenant_id on every query)

---

## ══════════════════════════════════════════════
## SECTION 17 — CODE QUALITY TOOLING
## ══════════════════════════════════════════════

### Tools used (enforce via CI)
```toml
# pyproject.toml (at repo root)
[tool.ruff]
target-version = "py312"
line-length = 100
select = ["E", "F", "W", "I", "N", "UP", "B", "A", "C4", "SIM"]
ignore = ["E501"]  # line length handled by formatter

[tool.ruff.isort]
known-first-party = ["dwm_shared"]

[tool.mypy]
python_version = "3.12"
strict = false
ignore_missing_imports = true
check_untyped_defs = true
warn_return_any = true
warn_unused_ignores = true

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
filterwarnings = ["ignore::DeprecationWarning"]
```

### Pre-commit hooks (`.pre-commit-config.yaml`)
```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.4.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.9.0
    hooks:
      - id: mypy
        additional_dependencies: [pydantic, sqlalchemy]
```

---

## ══════════════════════════════════════════════
## SECTION 18 — QUICK REFERENCE CHECKLIST
## ══════════════════════════════════════════════

Use this checklist before committing any backend code:

### For every new endpoint:
- [ ] `response_model=ApiResponse[SomeSchema]` on route decorator
- [ ] `Depends(require_permission(...))` for auth
- [ ] `tenant_id` flows from `user.tenant_id` into all service calls
- [ ] `await db.commit()` after service call in router
- [ ] `background_tasks.add_task(emit_audit, ...)` on mutating endpoints
- [ ] Summary and description on route decorator

### For every service method:
- [ ] Returns Pydantic schema, not ORM model
- [ ] Validates external dependencies via HTTP clients before DB write
- [ ] Calls `publish_event()` before `await db.flush()`
- [ ] Raises typed exceptions (NotFoundError, ValidationError, etc.)
- [ ] Logs using structlog with bound tenant_id and actor_id

### For every repository method:
- [ ] `tenant_id` in every WHERE clause
- [ ] `active_flag == True` in every read query (unless explicitly fetching inactive)
- [ ] `version_no` check in `update()` method
- [ ] `await db.flush()` not `await db.commit()`

### For every Pydantic schema:
- [ ] Request schemas: `str_strip_whitespace = True`, `Field(...)` with description
- [ ] Update schemas: `version_no: int = Field(..., ge=1)`
- [ ] Response schemas: `from_attributes = True`
- [ ] No sensitive fields exposed in response schemas

### For every new table:
- [ ] Inherits from `DomainModel`
- [ ] `UNIQUE(tenant_id, code)` constraint where applicable
- [ ] Index on `(tenant_id, status)`, `(tenant_id, active_flag)`
- [ ] Corresponding Alembic migration with working `downgrade()`

### Before pushing:
- [ ] `make lint` passes (ruff + mypy)
- [ ] `make test-unit` passes
- [ ] No hardcoded tenant IDs, secrets, or connection strings
- [ ] No `print()` statements — use `logger.info/debug/warning/error()`
- [ ] No `pass` in function bodies
- [ ] No bare `except:` clauses — always catch specific exceptions
