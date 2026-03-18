# Architecture Overview — DWM Platform

## System Summary
The DWM Platform is a multi-tenant Daily Work Management system built as a
monorepo with a React + TypeScript frontend and 4 Python FastAPI microservices
behind an API gateway.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    React Frontend                        │
│              (Vite + TypeScript + shadcn/ui)             │
└────────────────────────┬────────────────────────────────┘
                         │ HTTPS
                         ▼
┌─────────────────────────────────────────────────────────┐
│              API Gateway (port 8000)                     │
│         JWT Validation + Route Proxying                  │
└────┬────────────┬────────────┬────────────┬─────────────┘
     │            │            │            │
     ▼            ▼            ▼            ▼
┌─────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐
│  Core   │ │Standards │ │Operations│ │Governance │
│  :8001  │ │  :8002   │ │  :8003   │ │  :8004    │
└────┬────┘ └────┬─────┘ └────┬─────┘ └─────┬─────┘
     └───────────┴────────────┴─────────────┘
                               │
                         ┌─────▼──────┐
                         │ PostgreSQL  │
                         │  + Redis   │
                         └────────────┘
```

## Service Responsibilities

### Core Service (port 8001)
- User authentication (JWT issuance + refresh)
- Organization hierarchy management
- Position registry and role sheets
- People and assignment management
- Tenant configuration

### Standards Service (port 8002)
- Process registry and PFC (Process Flow Chart) designer
- SOP authoring, versioning, and lifecycle management
- Measure (KPI definition) library
- RAG threshold configuration

### Operations Service (port 8003)
- Daily KPI data entry and tracking
- Daily Management Cadence (DMC) sessions
- Abnormality management (PDCA workflow)
- Corrective action tracking

### Governance Service (port 8004)
- Approval workflow management
- Document revision tracking
- Impact analysis for process changes
- Audit log and event history
- Notifications

## Data Flow
1. User authenticates via Core → receives JWT
2. Frontend includes JWT in every request header
3. Gateway validates JWT, proxies to correct service
4. Service validates permissions, performs operation
5. State changes emit domain events (via outbox)
6. Governance service listens to events for audit/notifications
