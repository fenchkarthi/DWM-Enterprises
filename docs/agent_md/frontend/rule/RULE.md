# DWM Platform — Project Standards & Rules
**Version**: 1.0.0  
**Status**: Production Grade  
**Architecture**: Microservices + Event-Driven | Cloud-Native on Azure AKS

---

## TABLE OF CONTENTS

1. [Architecture Rules](#1-architecture-rules)
2. [Database Rules](#2-database-rules)
3. [Backend Rules — Python](#3-backend-rules--python)
4. [Frontend Rules — React + Ant Design](#4-frontend-rules--react--ant-design)
5. [Ant Design Component Standards](#5-ant-design-component-standards)
6. [State & Data Patterns](#6-state--data-patterns)
7. [API & Services Layer](#7-api--services-layer)
8. [Event Rules](#8-event-rules)
9. [Access Control — RBAC & ABAC](#9-access-control--rbac--abac)
10. [Error Handling & Async](#10-error-handling--async)
11. [Security Standards](#11-security-standards)
12. [Deployment Rules — Azure + Kubernetes](#12-deployment-rules--azure--kubernetes)
13. [Observability](#13-observability)
14. [Absolute Prohibitions](#14-absolute-prohibitions)
15. [Production Readiness Checklist](#15-production-readiness-checklist)

---

## 1. ARCHITECTURE RULES

- **Style**: Microservices + Event-Driven Architecture (EDA)
- **11 services**, one container per service, deployed on **Azure Kubernetes Service (AKS)**
- Services communicate via:
  - **REST over HTTPS** (sync) — for commands, validations, immediate UI reads
  - **Azure Service Bus** (async) — for lifecycle events, audit propagation, read-model refresh
- API URI pattern: `/api/v1/{service-domain}/{resource}`
  - Examples: `/api/v1/processes`, `/api/v1/standardization/sops`, `/api/v1/governance/approvals`
- All external traffic routes through **API Gateway** (rate limiting, auth, routing, logging)
- **No service writes to another service's database — ever**
- Cross-service references use **soft FKs**, validated via service APIs or events
- Every service must be **stateless** — no in-memory state between requests
- Multi-tenant: every API call and DB query must be scoped by `tenant_id`

---

## 2. DATABASE RULES

### Strategy: Dedicated DB per Service

Use **one Azure PostgreSQL Flexible Server** with **11 separate databases** — one per service:

```
Azure PostgreSQL Flexible Server
├── db_identity
├── db_organization
├── db_role_assignment
├── db_process
├── db_pfc
├── db_sop
├── db_measures
├── db_governance
├── db_notification
├── db_audit
└── db_configuration
```

### Rules

- Every domain table **must include `tenant_id`** — all unique constraints and indexes must be tenant-aware
- **Hard FK constraints** are only allowed **within the same service DB**
- **Cross-service references** must use **soft FK** (plain column, no constraint) — enforced via service API or event validation
- **No cascade deletes** on governed objects — use soft deactivation (`active_flag`, `lifecycle_state`)
- Versioned objects require both a **current state table** and a **version snapshot table**
- Cross-service data joins are **forbidden** — use **projection tables** built from consumed events
- All DB credentials stored in **Kubernetes Secrets / Azure Key Vault** — never hardcoded
- Indexing minimum pattern: `tenant + status`, `tenant + code`, `tenant + FK`, `tenant + effective_dates`
- Use `processed_event` table per service for **idempotent event consumption**

---

## 3. BACKEND RULES — Python

### Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Language |
| FastAPI | REST API framework |
| SQLAlchemy 2.0+ | ORM |
| Alembic | DB migrations |
| Pydantic v2 | Request/response validation |
| Pytest | Testing |
| Azure Service Bus SDK | Event publishing & consuming |

### Rules

- One **Python service per container** — fully independent
- Each service exposes **resource-oriented REST APIs** (JSON, versioned `/api/v1/`)
- All commands must **validate with Pydantic before persisting**
- Services must **publish events** on every meaningful state change (e.g. `SOPApproved`, `ProcessCreated`, `MeasureThresholdBreached`)
- Services must **consume events idempotently** — always check `processed_event` before processing
- **OAuth2 + JWT** for authentication; **RBAC** enforced at gateway + service level
- Secrets and DB connection strings via **Kubernetes Secrets** — never in code or env files committed to repo
- No direct database access across service boundaries
- Use **structured logging** (JSON format) — never `print()` in production
- Every API response must follow the standard envelope:

```python
# Success
{ "data": <T>, "meta": { "tenant_id": "...", "request_id": "..." } }

# Paginated
{ "data": [...], "meta": { "page": 1, "page_size": 20, "total": 100 } }

# Error
{ "error": { "code": "VALIDATION_ERROR", "message": "...", "details": [...] } }
```

---

## 4. FRONTEND RULES — React + Ant Design

### Tech Stack

| Technology | Version | Usage |
|---|---|---|
| React | 19.2+ | UI Library (Function components only) |
| Vite | 7.0+ | Build Tool & Dev Server |
| TypeScript | 5.9+ | Language (Strict mode) |
| **Ant Design** | **5.x (latest)** | **SOLE UI component library** |
| Tailwind CSS | 4.2+ | Utility styling (tokens & layout only) |
| TanStack Query | 5.0+ | Server State Management |
| Zustand | 5.0+ | Global UI State Management |
| React Hook Form | 7.71+ | Form Management |
| Zod | 4.0+ | Schema Validation |
| Lucide React | Latest | Iconography |
| i18next / react-i18next | Latest | Internationalization |

### Folder Structure — Feature-Based

```
src/
  app/                  # Global providers, router, layout, App.tsx
  components/           # Global shared UI components (Ant Design wrappers)
  config/               # env.ts, constants.ts, permissions.ts
  features/
    {feature}/
      components/       # UI components (PascalCase.tsx)
      hooks/            # React hooks (useCamelCase.ts)
      services/         # API logic (featureService.ts) — no React imports
      types/            # TS interfaces & Zod schemas
      index.ts          # Public API — strict boundary
  hooks/                # Global shared hooks
  lib/                  # httpClient.ts, logger.ts
  stores/               # Zustand global UI stores
  utils/                # formatters.ts, helpers
```

**Rule**: Features must be self-contained. Import only from their `index.ts`.

### TypeScript Rules

- **No `any`** — use `unknown` or specific interfaces
- **No enums** — use string unions (`'active' | 'inactive'`)
- **No `React.FC`** — type props directly: `function MyComponent({ prop }: MyProps)`
- Interfaces for all API responses and DTOs
- `tsc --noEmit` must pass with **0 errors** before any commit

### Naming Conventions

- Components: `PascalCase.tsx`
- Hooks: `useCamelCase.ts`
- Services: `featureService.ts`
- Stores: `useFeatureStore.ts`
- Types: `feature.types.ts`

---

## 5. ANT DESIGN COMPONENT STANDARDS

> Ant Design is the **only** UI library. Never use raw HTML elements where an Ant Design component exists.

### Component Mapping for DWM

| UI Element | Ant Design Component | Key Props |
|---|---|---|
| Primary button | `Button` | `type="primary"`, `loading`, `icon`, `danger` |
| Text input | `Input` | `placeholder`, `allowClear`, `prefix` |
| Number input | `InputNumber` | `min`, `max`, `step`, `precision` |
| Date picker | `DatePicker` | `format`, `disabledDate`, `showTime` |
| Dropdown select | `Select` | `options`, `showSearch`, `allowClear`, `mode` |
| Data table | `Table` | `columns`, `dataSource`, `pagination`, `rowSelection` |
| Tree structure | `Tree` | `treeData`, `checkable`, `onSelect` |
| Modal/Dialog | `Modal` | `open`, `onOk`, `onCancel`, `title`, `footer` |
| Drawer | `Drawer` | `open`, `onClose`, `placement`, `width` |
| Alert/Notification | `Alert` / `notification` | `type` ('success' \| 'error' \| 'warning' \| 'info') |
| Toast message | `message` API | `message.success()`, `message.error()` |
| Form + validation | `Form` + `Form.Item` | `name`, `rules`, `validateTrigger` |
| Loading spinner | `Spin` | `spinning`, `tip`, `size` |
| Multi-step workflow | `Steps` | `current`, `items`, `status` |
| Breadcrumb nav | `Breadcrumb` | `items` |
| Tabs | `Tabs` | `items`, `activeKey`, `onChange` |
| Card layout | `Card` | `title`, `extra`, `bordered` |
| Tag / badge | `Tag` / `Badge` | `color`, `status` |
| Page layout | `Layout` + `Sider` | `collapsed`, `trigger` |
| Empty state | `Empty` | `description`, `image` |
| Popconfirm | `Popconfirm` | `title`, `onConfirm`, `okText`, `cancelText` |
| Org chart / tree | `Tree` or `TreeSelect` | `treeData`, `fieldNames` |
| Timeline (audit) | `Timeline` | `items`, `mode` |

### Ant Design Rules

- Use **Ant Design ConfigProvider** at app root to set global theme tokens
- Set `locale` via ConfigProvider for i18n — never hardcode UI strings
- Use `Form` + `Form.Item` for all forms — do not use raw `<form>` tags
- Use `notification` API for async success/error feedback (not inline alerts)
- Use `message` API for transient feedback (save success, copy, etc.)
- Use `Modal.confirm()` for destructive action confirmations
- Use `Table` with server-side pagination — never load all records client-side
- Use `Spin` for all async loading states — never leave UI in blank state

---

## 6. STATE & DATA PATTERNS

### Server State — TanStack Query

- Use `useQuery` for all GET operations
- Use `useMutation` for all POST / PUT / DELETE operations
- Always pass `signal` to service functions for request cancellation
- Invalidate relevant query keys on mutation success
- **Never wrap `useQuery` or `useMutation` in `try-catch`** — read errors from `isError` / `error` states

```typescript
const { data, isLoading, isError, error } = useQuery({
  queryKey: ['sops', tenantId, filters],
  queryFn: ({ signal }) => sopService.getAll(filters, signal),
});
```

### Global UI State — Zustand

- Use Zustand **only for UI state** (sidebar collapsed, active modal, selected filters)
- **Never store server/API data in Zustand**
- Organize into slices by feature

### Local State

- Use `useState` only for simple component-level UI toggles

### Forms — React Hook Form + Zod

- All forms must use `useForm` + `zodResolver`
- Define Zod schemas in `features/{feature}/types/`
- Validations must fire **before** any API call
- Show field-level errors using `Form.Item` `help` and `validateStatus` props

---

## 7. API & SERVICES LAYER

- **Location**: `features/{feature}/services/` — pure async functions, no React imports
- **HTTP Client**: Use the configured axios instance from `@/lib/httpClient` only — never import axios directly
- **Error handling**: Services must **NOT use `try/catch`** — errors are classified in the HTTP interceptor and thrown as typed `AppError` objects
- **Env vars**: Access only via `src/config/env.ts` (validated by Zod at startup)
- **All responses** must conform to `ApiResponse<T>` or `PaginatedResponse<T>`

```typescript
// services/sopService.ts
import { httpClient } from '@/lib/httpClient';
import type { SOP, PaginatedResponse } from '../types/sop.types';

export const sopService = {
  getAll: (filters: SOPFilters, signal: AbortSignal) =>
    httpClient.get<PaginatedResponse<SOP>>('/api/v1/standardization/sops', { params: filters, signal }),

  approve: (sopId: string, payload: ApproveSOPDto) =>
    httpClient.post<ApiResponse<SOP>>(`/api/v1/governance/approvals/sops/${sopId}`, payload),
};
```

---

## 8. EVENT RULES

### Core Events

| Event | Producer | Consumers |
|---|---|---|
| `ProcessCreated` | Process Registry | PFC Service, Audit |
| `PFCUpdated` | PFC Service | SOP Service, Audit |
| `SOPApproved` | Governance Service | Measures, Notification, Audit |
| `SOPStepLinkedToMeasure` | SOP Service | Measures, Audit |
| `StandardChanged` | Governance Service | Notification, Audit |
| `MeasureThresholdBreached` | Measures Service | Notification, Audit |
| `AssignmentCreated` | Assignment Service | Role & Position, Audit |
| `ApprovalRequested` | Governance Service | Notification, Audit |

### Rules

- Event broker: **Azure Service Bus**
- Every event must include: `event_id`, `event_type`, `tenant_id`, `aggregate_id`, `aggregate_type`, `occurred_at`, `correlation_id`
- Every consumer logs to `processed_event` table before processing — **idempotency is mandatory**
- Frontend receives real-time updates via **WebSocket or Server-Sent Events (SSE)** through the API Gateway
- Events are the **only** mechanism for cross-service data sharing — no cross-DB joins

---

## 9. ACCESS CONTROL — RBAC & ABAC

- **Pattern**: RBAC (Role-Based) outer gate + ABAC (Attribute-Based) inner gate
- **Tools**: `usePermission()`, `PermissionGate`, `useAbility()`, `AbilityGate`
- **RBAC**: Resource:Action string convention — e.g. `sops:approve`, `processes:create`, `measures:read`
- **ABAC**: Pure function conditions — e.g. `isOwner`, `isDraft`, `isPendingApproval`
- **Route Guard**: Every protected route must be wrapped in `ProtectedRoute`
- RBAC enforced at both **API Gateway level** and **service level**
- Ant Design components: use `disabled` prop + `PermissionGate` to hide/disable privileged actions

---

## 10. ERROR HANDLING & ASYNC

- **Server-state errors**: Read from TanStack Query `isError` / `error` — do NOT wrap in `try-catch`
- **Non-query async** (WebSocket, subscriptions, side effects): Use `try-catch-finally` inside custom hooks only — never inside components
- **Logging**: Use `logger.*` from `@/lib/logger` — never `console.log` in production
- **Mandatory UI states**:
  - Loading: `<Spin spinning={isLoading} />`
  - Error: `<Alert type="error" message={error.message} />`
  - Empty: `<Empty description="No data found" />`
- **Error Boundary**: Wrap app root and high-risk features in `<ErrorBoundary>`

---

## 11. SECURITY STANDARDS

- **Auth tokens**: Store in `sessionStorage` only — read by the HTTP request interceptor. Never in `localStorage` or Zustand
- **Auth protocol**: OAuth2 + JWT on all APIs
- **Authorization**: RBAC enforced at gateway + service level
- **Input sanitization**: All user input validated by **Zod** (frontend) and **Pydantic** (backend)
- **XSS prevention**: Sanitize rich-text/HTML inputs with **DOMPurify**
- **HTTPS**: Mandatory for all outbound requests in production
- **Secrets**: All secrets via **Azure Key Vault** + **Kubernetes Secrets** — never in code or `.env` files committed to repo
- **Dependency audit**: `npm audit` before every frontend release
- **Data encryption**: At rest (Azure PostgreSQL encryption) and in transit (TLS)

---

## 12. DEPLOYMENT RULES — Azure + Kubernetes

### Container Rules

- One **Dockerfile per service**
- Base image: `python:3.12-slim` (backend), `node:20-alpine` (frontend build)
- No secrets in Docker images — inject via Kubernetes Secrets at runtime
- Health check endpoints: `GET /health` (liveness) and `GET /ready` (readiness) on every service

### Kubernetes Rules

- One **Deployment + Service** manifest per microservice
- DB connection strings in **Kubernetes Secrets**
- Environment config via **ConfigMaps**
- Use **Horizontal Pod Autoscaler (HPA)** for stateless services
- **Ingress Controller** (NGINX or Azure Application Gateway) → API Gateway → Services
- Namespace isolation per environment: `dwm-dev`, `dwm-staging`, `dwm-prod`

### Azure Services

| Azure Service | Purpose |
|---|---|
| Azure Kubernetes Service (AKS) | Container orchestration |
| Azure PostgreSQL Flexible Server | 11 databases (one per service) |
| Azure Service Bus | Event bus / message broker |
| Azure API Management | API Gateway |
| Azure Key Vault | Secrets management |
| Azure Container Registry (ACR) | Docker image storage |
| Azure AD | Identity federation / SSO |

---

## 13. OBSERVABILITY

- **Distributed tracing**: OpenTelemetry (all services must instrument)
- **Metrics**: Prometheus scraping all service pods
- **Dashboards**: Grafana (service health, latency, error rates, event lag)
- **Centralized logs**: Structured JSON logs → Azure Monitor / Log Analytics
- **Alerting**: Alert rules on threshold breach, pod restarts, event consumer lag

---

## 14. ABSOLUTE PROHIBITIONS

| ❌ Never Do This |
|---|
| Write to another service's database |
| Use hard FK constraints across service DBs |
| Store server/API data in Zustand |
| Use `any` in TypeScript |
| Use raw `<button>`, `<input>`, `<select>` HTML where Ant Design component exists |
| Use any UI library other than **Ant Design** (no MUI, Radix, Shadcn, etc.) |
| Hardcode secrets, API keys, or connection strings |
| Use `console.log` in production code |
| Wrap TanStack Query calls in `try-catch` |
| Import axios directly — use `httpClient` only |
| Cross-DB joins between services |
| Skip `processed_event` check in event consumers |
| Store auth tokens in `localStorage` |
| Use Python `print()` in production |
| Deploy without health check endpoints |

---

## 15. PRODUCTION READINESS CHECKLIST

### Frontend
- [ ] `tsc --noEmit` passes with 0 errors
- [ ] 100% Ant Design component usage — no raw HTML elements
- [ ] WCAG 2.1 AA compliant (labels, aria attributes, focus management)
- [ ] Responsive tested at 375px, 768px, 1024px, 1440px
- [ ] RBAC/ABAC applied to all privileged actions and routes
- [ ] All async operations have loading, error, and empty states
- [ ] `npm audit` — 0 high/critical vulnerabilities
- [ ] All strings use i18n keys — no hardcoded UI text

### Backend
- [ ] All endpoints require JWT validation
- [ ] All inputs validated with Pydantic before DB write
- [ ] Events published on all state changes
- [ ] `processed_event` idempotency check in all consumers
- [ ] Health (`/health`) and readiness (`/ready`) endpoints implemented
- [ ] Structured JSON logging — no `print()` statements
- [ ] Alembic migrations tested on clean DB

### Infrastructure
- [ ] Secrets in Azure Key Vault / Kubernetes Secrets — not in code
- [ ] HPA configured for all stateless services
- [ ] Observability: OpenTelemetry tracing enabled
- [ ] `tenant_id` scoping verified on all DB queries

---

## RELATIONSHIP TO PROJECT DOCUMENTS

This standards file must be read alongside:

- `DWM-1_2_Architecture_Overview.md`
- `DWM-1_2_System_Design.md`
- `DWM-1_2_Technical_Specification.md`
- `DWM-1_2_Data_Schema.md`
- `DWM-1_2_Data_Contracts.md`
- `DWM-1_2_Event_Schema.md`
- `DWM-1_2_Functional_Specification.md`
- `DWM-1_2_UX_Specification.md`

---

*DWM Platform Standards v1.0.0 — Generated from Architecture Docs + Client Requirements*
