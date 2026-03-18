# SOP Flow Keeper — Project Overview

## What This Project Is
A Daily Work Management (DWM) platform for manufacturing and operations
organizations. Grounded in Lean and Japanese TQM principles.

## Core Business Concepts (Understand These First)
- **Position-Based Ownership**: Every governed object (SOP, Process, Measure)
  is owned by a POSITION, not a person. When a person leaves, ownership
  auto-transfers to whoever fills the position next.
- **Standard Lifecycle**: DRAFT → SUBMITTED → APPROVED → EFFECTIVE → SUPERSEDED
- **Ownership Resolution**: Position → Active Assignment → Person (with context filtering)
- **Governance Gate**: Nothing goes EFFECTIVE without completed ApprovalRequest
- **Multi-Tenant**: All data is scoped by tenant_id. Never show cross-tenant data.

## The 4 Services
- **Core** (8001): Identity, Org, Positions, Role Sheets, People, Assignments, Config
- **Standards** (8002): Processes, PFC Designer, SOP Library, Measures
- **Operations** (8003): KPI Entry, Daily Cadence, Abnormalities, PDCA
- **Governance** (8004): Approvals, Revisions, Impact Analysis, Audit, Notifications

## Technology
- Frontend: React 18 + TypeScript + Tailwind CSS + shadcn/ui
- Backend: Python 3.12 + FastAPI + SQLAlchemy async + asyncpg
- Database: PostgreSQL (Azure PostgreSQL in production)
- Cache: Redis
- Auth: JWT (HS256, 1hr access + 7day refresh)

## User Roles (L0–L4)
- **L0 — Platform Admin**: Full access to all tenants and configuration
- **L1 — Tenant Admin**: Full access within their tenant
- **L2 — Department Head**: Manages their department, approves SOPs/Processes
- **L3 — Team Lead / Process Owner**: Authors SOPs, manages their process area
- **L4 — Operator**: Reads SOPs, records KPIs, raises abnormalities

## Key Business Flows
1. **SOP Authoring**: L3 authors → L2/L1 approves → EFFECTIVE
2. **Abnormality**: L4 raises → L3 owns RCA → L2 approves closure
3. **Daily Cadence**: L4 records KPIs → L3 monitors → L2 escalates on miss
4. **Process Change**: L3 proposes → Impact analysis → L2 approval → SOP revision
