-- ╔══════════════════════════════════════════════════════════════════════╗
-- ║   DWM PLATFORM — COMPLETE POSTGRESQL DATABASE SETUP                  ║
-- ║   Run this file sequentially in one shot against a blank database     ║
-- ║   Order: Extensions → Schemas → Functions → Tables → Indexes →       ║
-- ║           Constraints → RLS Policies → Triggers → Seed Data          ║
-- ╚══════════════════════════════════════════════════════════════════════╝

-- ══════════════════════════════════════════════════════════════
-- STEP 0: CONNECT TO YOUR DATABASE FIRST
-- ══════════════════════════════════════════════════════════════
-- psql -h localhost -U postgres -c "CREATE DATABASE dwm_platform;"
-- psql -h localhost -U postgres -d dwm_platform -f this_file.sql

-- ══════════════════════════════════════════════════════════════
-- STEP 1: EXTENSIONS
-- ══════════════════════════════════════════════════════════════

CREATE EXTENSION IF NOT EXISTS "pgcrypto";      -- gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS "pg_trgm";       -- trigram indexes for search
CREATE EXTENSION IF NOT EXISTS "btree_gin";     -- GIN indexes for composite queries
CREATE EXTENSION IF NOT EXISTS "unaccent";      -- accent-insensitive search

-- ══════════════════════════════════════════════════════════════
-- STEP 2: SCHEMAS (one per service domain)
-- ══════════════════════════════════════════════════════════════

CREATE SCHEMA IF NOT EXISTS identity;           -- Auth, users, tokens
CREATE SCHEMA IF NOT EXISTS org;                -- Organization hierarchy
CREATE SCHEMA IF NOT EXISTS roles;              -- Positions, role sheets
CREATE SCHEMA IF NOT EXISTS assignments;        -- People, assignments, delegation
CREATE SCHEMA IF NOT EXISTS processes;          -- Process registry
CREATE SCHEMA IF NOT EXISTS standards;          -- PFC, SOP, versions, attachments
CREATE SCHEMA IF NOT EXISTS measures;           -- Measures, targets, entries
CREATE SCHEMA IF NOT EXISTS governance;         -- Approvals, revisions, impact
CREATE SCHEMA IF NOT EXISTS operations;         -- KPI entry, cadence, abnormalities
CREATE SCHEMA IF NOT EXISTS config;             -- Tenant configuration
CREATE SCHEMA IF NOT EXISTS audit;              -- Audit events, change log
CREATE SCHEMA IF NOT EXISTS notifications;      -- Notification queue
CREATE SCHEMA IF NOT EXISTS events;             -- Domain event outbox

COMMENT ON SCHEMA identity     IS 'Authentication and identity management';
COMMENT ON SCHEMA org          IS 'Organizational hierarchy and structure';
COMMENT ON SCHEMA roles        IS 'Positions, role sheets, responsibilities';
COMMENT ON SCHEMA assignments  IS 'People, assignments, delegation';
COMMENT ON SCHEMA processes    IS 'Process registry and applicability';
COMMENT ON SCHEMA standards    IS 'PFC, SOP, versioning, attachments';
COMMENT ON SCHEMA measures     IS 'Measures, KPI, targets, entries';
COMMENT ON SCHEMA governance   IS 'Approval workflows, revisions, impact analysis';
COMMENT ON SCHEMA operations   IS 'Daily operations, cadence, abnormalities';
COMMENT ON SCHEMA config       IS 'Tenant and dimension configuration';
COMMENT ON SCHEMA audit        IS 'Audit trail and change history';
COMMENT ON SCHEMA notifications IS 'In-app and email notification queue';
COMMENT ON SCHEMA events       IS 'Domain event outbox (Outbox Pattern)';

-- ══════════════════════════════════════════════════════════════
-- STEP 3: SHARED FUNCTIONS
-- ══════════════════════════════════════════════════════════════

-- Auto-update updated_at on every row modification
CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Auto-increment version_no on every update
CREATE OR REPLACE FUNCTION public.increment_version_no()
RETURNS TRIGGER AS $$
BEGIN
    NEW.version_no = OLD.version_no + 1;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Get current tenant from session variable (used by RLS policies)
CREATE OR REPLACE FUNCTION public.current_tenant_id()
RETURNS UUID AS $$
BEGIN
    RETURN current_setting('app.tenant_id', TRUE)::UUID;
EXCEPTION
    WHEN OTHERS THEN
        RETURN NULL;
END;
$$ LANGUAGE plpgsql STABLE;

-- ══════════════════════════════════════════════════════════════
-- STEP 4: IDENTITY SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE identity.user_account (
    user_account_id     UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    external_identity_id TEXT,
    username            TEXT        NOT NULL,
    email               TEXT        NOT NULL,
    password_hash       TEXT        NOT NULL,
    role                TEXT        NOT NULL
                        CHECK (role IN (
                            'PLATFORM_ADMIN','ORG_ADMIN','PROCESS_OWNER',
                            'STANDARD_AUTHOR','REVIEWER_APPROVER','OPERATOR'
                        )),
    position_id         UUID,                       -- soft FK → roles.position
    status              TEXT        NOT NULL DEFAULT 'ACTIVE'
                        CHECK (status IN ('ACTIVE','INACTIVE','SUSPENDED')),
    active_flag         BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no          INTEGER     NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_tenant_email UNIQUE (tenant_id, email)
);

COMMENT ON TABLE identity.user_account IS 'Platform users with role-based access. One row per user per tenant.';
COMMENT ON COLUMN identity.user_account.role IS 'PLATFORM_ADMIN|ORG_ADMIN|PROCESS_OWNER|STANDARD_AUTHOR|REVIEWER_APPROVER|OPERATOR';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE identity.refresh_token (
    token_id        UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID        NOT NULL REFERENCES identity.user_account(user_account_id) ON DELETE CASCADE,
    token_hash      TEXT        NOT NULL UNIQUE,
    expires_at      TIMESTAMPTZ NOT NULL,
    revoked         BOOLEAN     NOT NULL DEFAULT FALSE,
    revoked_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE identity.refresh_token IS 'JWT refresh tokens stored as hashes for server-side revocation.';

-- ══════════════════════════════════════════════════════════════
-- STEP 5: ORG SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE org.organization_unit (
    org_unit_id         UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    code                TEXT        NOT NULL,
    name                TEXT        NOT NULL,
    type                TEXT        NOT NULL
                        CHECK (type IN (
                            'ENTERPRISE','SITE','PLANT','DEPARTMENT',
                            'LINE','WORK_CELL','SHIFT','AREA'
                        )),
    parent_org_unit_id  UUID        REFERENCES org.organization_unit(org_unit_id),
    effective_from      DATE,
    effective_to        DATE,
    active_flag         BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no          INTEGER     NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_ou_tenant_code    UNIQUE (tenant_id, code),
    CONSTRAINT chk_ou_no_self_ref   CHECK  (parent_org_unit_id <> org_unit_id),
    CONSTRAINT chk_ou_effective_dates CHECK (
        effective_to IS NULL OR effective_from IS NULL OR effective_to > effective_from
    )
);

COMMENT ON TABLE org.organization_unit IS 'Hierarchical organizational structure. Supports Enterprise→Site→Plant→Department→Line→WorkCell→Shift→Area.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE org.organization_head (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    org_unit_id         UUID        NOT NULL REFERENCES org.organization_unit(org_unit_id),
    person_id           UUID        NOT NULL,           -- soft FK → assignments.person
    role_type           TEXT        NOT NULL,
    effective_from      DATE        NOT NULL,
    effective_to        DATE,
    active_flag         BOOLEAN     NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE org.organization_head IS 'Leadership assignments per org unit with effective dating.';

-- ══════════════════════════════════════════════════════════════
-- STEP 6: ROLES SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE roles.position (
    position_id             UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    code                    TEXT        NOT NULL,
    name                    TEXT        NOT NULL,
    scope_type              TEXT        CHECK (scope_type IN ('GLOBAL_TEMPLATE','LOCAL')),
    org_unit_id             UUID,                       -- soft FK → org.organization_unit
    reports_to_position_id  UUID        REFERENCES roles.position(position_id),
    level                   INTEGER,
    can_own_process         BOOLEAN     NOT NULL DEFAULT FALSE,
    can_review              BOOLEAN     NOT NULL DEFAULT FALSE,
    can_approve             BOOLEAN     NOT NULL DEFAULT FALSE,
    can_audit               BOOLEAN     NOT NULL DEFAULT FALSE,
    active_flag             BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no              INTEGER     NOT NULL DEFAULT 1,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_pos_tenant_code UNIQUE (tenant_id, code)
);

COMMENT ON TABLE roles.position IS 'Position catalog. Positions own processes, not people. Core of position-centric ownership model.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE roles.role_sheet (
    role_sheet_id               UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id                   UUID        NOT NULL,
    level                       TEXT        NOT NULL
                                CHECK (level IN ('ENTERPRISE','SITE','DEPARTMENT','POSITION')),
    parent_role_sheet_id        UUID        REFERENCES roles.role_sheet(role_sheet_id),
    position_id                 UUID        REFERENCES roles.position(position_id),
    org_unit_id                 UUID,                   -- soft FK → org.organization_unit
    purpose                     TEXT,
    authority_matrix_json       JSONB       NOT NULL DEFAULT '{}',
    competency_requirements_json JSONB      NOT NULL DEFAULT '[]',
    status                      TEXT        NOT NULL DEFAULT 'DRAFT'
                                CHECK (status IN (
                                    'DRAFT','SUBMITTED','APPROVED','EFFECTIVE','SUPERSEDED','RETIRED','REWORK'
                                )),
    effective_from              DATE,
    effective_to                DATE,
    active_flag                 BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no                  INTEGER     NOT NULL DEFAULT 1,
    created_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE roles.role_sheet IS '4-level role sheet inheritance: ENTERPRISE→SITE→DEPARTMENT→POSITION. Stores authority matrix as JSONB.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE roles.role_sheet_responsibility (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    role_sheet_id       UUID        NOT NULL REFERENCES roles.role_sheet(role_sheet_id) ON DELETE CASCADE,
    responsibility_type TEXT        NOT NULL
                        CHECK (responsibility_type IN (
                            'GENERAL','PROCESS','STANDARD','MEASURE','AUDIT','TRAINING'
                        )),
    description         TEXT        NOT NULL,
    display_order       INTEGER     NOT NULL DEFAULT 0,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE roles.role_sheet_process_ref (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    role_sheet_id       UUID        NOT NULL REFERENCES roles.role_sheet(role_sheet_id) ON DELETE CASCADE,
    process_id          UUID        NOT NULL,           -- soft FK → processes.process
    relationship_type   TEXT        NOT NULL
                        CHECK (relationship_type IN ('OWNER','PARTICIPANT','REVIEWER','APPROVER')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE roles.role_sheet_measure_ref (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    role_sheet_id       UUID        NOT NULL REFERENCES roles.role_sheet(role_sheet_id) ON DELETE CASCADE,
    measure_id          UUID        NOT NULL,           -- soft FK → measures.measure
    reference_scope     TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ══════════════════════════════════════════════════════════════
-- STEP 7: ASSIGNMENTS SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE assignments.person (
    person_id           UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    employee_code       TEXT        NOT NULL,
    full_name           TEXT        NOT NULL,
    email               TEXT        NOT NULL,
    employment_type     TEXT        NOT NULL
                        CHECK (employment_type IN ('EMPLOYEE','CONTRACTOR','TEMPORARY')),
    home_org_unit_id    UUID,                           -- soft FK → org.organization_unit
    status              TEXT        NOT NULL DEFAULT 'ACTIVE'
                        CHECK (status IN ('ACTIVE','INACTIVE','ON_LEAVE')),
    joined_on           DATE,
    separated_on        DATE,
    active_flag         BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no          INTEGER     NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_person_tenant_code UNIQUE (tenant_id, employee_code)
);

COMMENT ON TABLE assignments.person IS 'Person master data. People are assigned TO positions, not the other way around.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE assignments.assignment (
    assignment_id       UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    person_id           UUID        NOT NULL REFERENCES assignments.person(person_id),
    position_id         UUID        NOT NULL,           -- soft FK → roles.position
    assignment_type     TEXT        NOT NULL
                        CHECK (assignment_type IN ('PERMANENT','TEMPORARY','ACTING','DELEGATED')),
    primary_flag        BOOLEAN     NOT NULL DEFAULT FALSE,
    effective_from      DATE        NOT NULL,
    effective_to        DATE,
    status              TEXT        NOT NULL DEFAULT 'ACTIVE'
                        CHECK (status IN ('ACTIVE','INACTIVE','EXPIRED')),
    active_flag         BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no          INTEGER     NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_assign_effective_dates CHECK (
        effective_to IS NULL OR effective_to > effective_from
    )
);

COMMENT ON TABLE assignments.assignment IS 'Person-to-position assignments. primary_flag resolves ambiguity when multiple assignments exist for same position.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE assignments.assignment_context (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    assignment_id       UUID        NOT NULL REFERENCES assignments.assignment(assignment_id) ON DELETE CASCADE,
    dimension           TEXT        NOT NULL,           -- e.g. 'site_id', 'department_id', 'shift'
    dimension_value     TEXT        NOT NULL,           -- e.g. 'SITE-CHN', 'DEPT-PROD', 'DAY'
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE assignments.assignment_context IS 'Flexible key-value context for assignments. Enables context-aware ownership resolution.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE assignments.responsibility_overlay (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    assignment_id       UUID        NOT NULL REFERENCES assignments.assignment(assignment_id),
    object_type         TEXT        NOT NULL
                        CHECK (object_type IN ('ROLE_PROFILE','PROCESS','SOP','MEASURE','AUTHORITY')),
    override_type       TEXT        NOT NULL
                        CHECK (override_type IN ('ADD','REMOVE','MODIFY')),
    field_path          TEXT        NOT NULL,
    old_value_json      JSONB,
    new_value_json      JSONB,
    reason_code         TEXT        NOT NULL,
    effective_from      DATE        NOT NULL,
    effective_to        DATE,
    status              TEXT        NOT NULL DEFAULT 'ACTIVE',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE assignments.delegation (
    delegation_id           UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    source_person_id        UUID        NOT NULL REFERENCES assignments.person(person_id),
    delegate_person_id      UUID        NOT NULL REFERENCES assignments.person(person_id),
    source_position_id      UUID        NOT NULL,       -- soft FK → roles.position
    delegated_scope_json    JSONB       NOT NULL DEFAULT '{}',
    effective_from          DATE        NOT NULL,
    effective_to            DATE        NOT NULL,
    status                  TEXT        NOT NULL DEFAULT 'ACTIVE'
                            CHECK (status IN ('ACTIVE','EXPIRED','REVOKED')),
    created_by              UUID,                       -- soft FK → identity.user_account
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_delegation_dates  CHECK (effective_to > effective_from),
    CONSTRAINT chk_no_self_delegation CHECK (source_person_id <> delegate_person_id)
);

-- ══════════════════════════════════════════════════════════════
-- STEP 8: PROCESSES SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE processes.process (
    process_id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    code                TEXT        NOT NULL,
    name                TEXT        NOT NULL,
    description         TEXT,
    owner_position_id   UUID,                           -- soft FK → roles.position
    parent_process_id   UUID        REFERENCES processes.process(process_id),
    criticality         TEXT        NOT NULL DEFAULT 'MEDIUM'
                        CHECK (criticality IN ('HIGH','MEDIUM','LOW')),
    status              TEXT        NOT NULL DEFAULT 'DRAFT'
                        CHECK (status IN (
                            'DRAFT','SUBMITTED','APPROVED','EFFECTIVE','SUPERSEDED','RETIRED','REWORK'
                        )),
    active_flag         BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no          INTEGER     NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_process_tenant_code UNIQUE (tenant_id, code),
    CONSTRAINT chk_process_no_self_ref CHECK (parent_process_id <> process_id)
);

COMMENT ON TABLE processes.process IS 'Process registry. Active processes must have an owner_position_id.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE processes.sub_process (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    process_id          UUID        NOT NULL REFERENCES processes.process(process_id) ON DELETE CASCADE,
    code                TEXT        NOT NULL,
    name                TEXT        NOT NULL,
    sequence_order      INTEGER     NOT NULL DEFAULT 0,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE processes.process_participant (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    process_id          UUID        NOT NULL REFERENCES processes.process(process_id) ON DELETE CASCADE,
    position_id         UUID        NOT NULL,           -- soft FK → roles.position
    relationship_type   TEXT        NOT NULL
                        CHECK (relationship_type IN ('OWNER','PARTICIPANT','REVIEWER','APPROVER')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_proc_participant UNIQUE (process_id, position_id, relationship_type)
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE processes.process_applicability (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    process_id          UUID        NOT NULL REFERENCES processes.process(process_id) ON DELETE CASCADE,
    dimension           TEXT        NOT NULL,
    dimension_value     TEXT        NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ══════════════════════════════════════════════════════════════
-- STEP 9: STANDARDS SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE standards.pfc (
    pfc_id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    code                TEXT        NOT NULL,
    description         TEXT,
    process_id          UUID        NOT NULL,           -- soft FK → processes.process
    owner_position_id   UUID,                           -- soft FK → roles.position
    status              TEXT        NOT NULL DEFAULT 'DRAFT'
                        CHECK (status IN (
                            'DRAFT','SUBMITTED','APPROVED','EFFECTIVE','SUPERSEDED','RETIRED','REWORK'
                        )),
    active_flag         BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no          INTEGER     NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_pfc_tenant_code UNIQUE (tenant_id, code)
);

COMMENT ON TABLE standards.pfc IS 'Process Flow Charts. Intermediate layer between Process and SOP. Required for full traceability chain.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE standards.pfc_node (
    pfc_node_id             UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    pfc_id                  UUID        NOT NULL REFERENCES standards.pfc(pfc_id) ON DELETE CASCADE,
    node_type               TEXT        NOT NULL
                            CHECK (node_type IN ('START','END','PROCESS','DECISION','DOCUMENT','IO')),
    label                   TEXT        NOT NULL,
    description             TEXT,
    critical_flag           BOOLEAN     NOT NULL DEFAULT FALSE,
    responsible_position_id UUID,                       -- soft FK → roles.position
    sequence_order          INTEGER,
    position_x              FLOAT       NOT NULL DEFAULT 0.0,
    position_y              FLOAT       NOT NULL DEFAULT 0.0,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE standards.pfc_node IS 'Canvas nodes for PFC flow chart. position_x/Y stores React Flow canvas coordinates.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE standards.pfc_connector (
    pfc_connector_id    UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    pfc_id              UUID        NOT NULL REFERENCES standards.pfc(pfc_id) ON DELETE CASCADE,
    from_node_id        UUID        NOT NULL REFERENCES standards.pfc_node(pfc_node_id) ON DELETE CASCADE,
    to_node_id          UUID        NOT NULL REFERENCES standards.pfc_node(pfc_node_id) ON DELETE CASCADE,
    label               TEXT,
    condition_expression TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_connector_no_self_loop CHECK (from_node_id <> to_node_id)
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE standards.sop (
    sop_id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    code                TEXT        NOT NULL,
    title               TEXT        NOT NULL,
    process_id          UUID,                           -- soft FK → processes.process
    pfc_id              UUID,                           -- soft FK → standards.pfc
    owner_position_id   UUID,                           -- soft FK → roles.position
    sop_type            TEXT,
    language_code       TEXT        NOT NULL DEFAULT 'en',
    criticality_flag    TEXT        CHECK (criticality_flag IN ('HIGH','MEDIUM','LOW')),
    status              TEXT        NOT NULL DEFAULT 'DRAFT'
                        CHECK (status IN (
                            'DRAFT','SUBMITTED','APPROVED','EFFECTIVE','SUPERSEDED','RETIRED','REWORK'
                        )),
    effective_from      DATE,
    effective_to        DATE,
    active_flag         BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no          INTEGER     NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_sop_tenant_code UNIQUE (tenant_id, code)
);

COMMENT ON TABLE standards.sop IS 'Standard Operating Procedures. Core governed standard. Must have owner_position_id before submission.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE standards.sop_step (
    sop_step_id             UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    sop_id                  UUID        NOT NULL REFERENCES standards.sop(sop_id) ON DELETE CASCADE,
    step_sequence           INTEGER     NOT NULL,
    title                   TEXT        NOT NULL,
    description             TEXT,
    responsible_position_id UUID,                       -- soft FK → roles.position
    linked_pfc_node_id      UUID,                       -- soft FK → standards.pfc_node
    input_definition        TEXT,
    output_definition       TEXT,
    evidence_requirement    TEXT,
    safety_note             TEXT,
    quality_note            TEXT,
    timing_rule             TEXT,
    conditional_expression  TEXT,
    critical_flag           BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_step_sop_seq UNIQUE (sop_id, step_sequence)
);

COMMENT ON TABLE standards.sop_step IS 'Structured work steps. critical_flag=TRUE requires evidence_requirement to be set.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE standards.standard_attachment (
    attachment_id       UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    object_type         TEXT        NOT NULL,           -- 'SOP', 'PFC', 'PROCESS'
    object_id           UUID        NOT NULL,
    file_name           TEXT        NOT NULL,
    storage_key         TEXT        NOT NULL,           -- path in object storage (S3/Azure Blob)
    mime_type           TEXT,
    file_size_bytes     BIGINT,
    uploaded_by         UUID,                           -- soft FK → identity.user_account
    version_no          INTEGER     NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE standards.standard_attachment IS 'File metadata only. Actual files stored in object storage. storage_key is the path.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE standards.standard_version (
    version_id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    object_type             TEXT        NOT NULL,       -- 'SOP', 'PFC', 'PROCESS', 'MEASURE'
    object_id               UUID        NOT NULL,
    version_no              INTEGER     NOT NULL,
    snapshot_payload_json   JSONB       NOT NULL,       -- full snapshot of the object at this version
    status                  TEXT        NOT NULL
                            CHECK (status IN ('DRAFT','APPROVED','EFFECTIVE','SUPERSEDED','RETIRED')),
    activated_at            TIMESTAMPTZ,
    superseded_at           TIMESTAMPTZ,
    created_by              UUID,                       -- soft FK → identity.user_account
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_version_object UNIQUE (tenant_id, object_type, object_id, version_no)
);

COMMENT ON TABLE standards.standard_version IS 'Immutable version snapshots for every governed standard. Enables version compare and audit trail.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE standards.standard_dependency_reference (
    id                      UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    source_object_type      TEXT        NOT NULL,
    source_object_id        UUID        NOT NULL,
    target_object_type      TEXT        NOT NULL,
    target_object_id        UUID        NOT NULL,
    dependency_type         TEXT        NOT NULL
                            CHECK (dependency_type IN ('LINKED','REFERENCED','DERIVED')),
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE standards.standard_dependency_reference IS 'Dependency graph between governed objects. Used by impact analysis engine to traverse chains.';

-- ══════════════════════════════════════════════════════════════
-- STEP 10: MEASURES SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE measures.measure (
    measure_id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    code                TEXT        NOT NULL,
    name                TEXT        NOT NULL,
    measure_type        TEXT        NOT NULL
                        CHECK (measure_type IN ('KPI','MP','MOP','CP')),
    owner_position_id   UUID,                           -- soft FK → roles.position
    unit_of_measure     TEXT,
    formula_expression  TEXT,
    source_type         TEXT        NOT NULL DEFAULT 'MANUAL'
                        CHECK (source_type IN ('MANUAL','CALCULATED','SYSTEM')),
    frequency_type      TEXT        NOT NULL DEFAULT 'DAILY'
                        CHECK (frequency_type IN ('REAL_TIME','DAILY','WEEKLY','MONTHLY')),
    criticality         TEXT        CHECK (criticality IN ('HIGH','MEDIUM','LOW')),
    status              TEXT        NOT NULL DEFAULT 'DRAFT'
                        CHECK (status IN ('DRAFT','SUBMITTED','PUBLISHED','RETIRED')),
    active_flag         BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no          INTEGER     NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_measure_tenant_code UNIQUE (tenant_id, code)
);

COMMENT ON TABLE measures.measure IS 'Measure definitions: KPI (daily), MP (managing point), MOP (method of operation), CP (check point).';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE measures.measure_link (
    measure_link_id     UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    measure_id          UUID        NOT NULL REFERENCES measures.measure(measure_id) ON DELETE CASCADE,
    linked_object_type  TEXT        NOT NULL,           -- 'SOP_STEP', 'SOP', 'PFC_NODE', 'PROCESS'
    linked_object_id    UUID        NOT NULL,
    link_scope_type     TEXT        NOT NULL
                        CHECK (link_scope_type IN ('PRIMARY','SECONDARY','REFERENCE')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE measures.measure_link IS 'Links measures to governed objects (SOP steps, PFC nodes). Required for traceability.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE measures.measure_target (
    measure_target_id   UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    measure_id          UUID        NOT NULL REFERENCES measures.measure(measure_id) ON DELETE CASCADE,
    target_type         TEXT        NOT NULL
                        CHECK (target_type IN ('STANDARD','STRETCH','MINIMUM')),
    target_value        NUMERIC(18,4),
    lower_limit         NUMERIC(18,4),
    upper_limit         NUMERIC(18,4),
    amber_threshold_pct NUMERIC(8,2),
    red_threshold_pct   NUMERIC(8,2),
    effective_from      DATE,
    effective_to        DATE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_target_range CHECK (
        (lower_limit IS NULL OR target_value IS NULL OR lower_limit <= target_value)
        AND
        (upper_limit IS NULL OR target_value IS NULL OR target_value <= upper_limit)
    ),
    CONSTRAINT chk_amber_less_red CHECK (
        amber_threshold_pct IS NULL OR red_threshold_pct IS NULL
        OR amber_threshold_pct < red_threshold_pct
    )
);

COMMENT ON TABLE measures.measure_target IS 'RAG thresholds for measures. Enforces lower ≤ target ≤ upper at DB level.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE measures.measure_threshold (
    id                      UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    measure_id              UUID        NOT NULL REFERENCES measures.measure(measure_id) ON DELETE CASCADE,
    threshold_type          TEXT        NOT NULL,
    breach_condition_json   JSONB       NOT NULL DEFAULT '{}',
    severity                TEXT        NOT NULL
                            CHECK (severity IN ('INFO','WARNING','CRITICAL')),
    notification_rule_json  JSONB       NOT NULL DEFAULT '{}',
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE measures.measure_source_definition (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    measure_id          UUID        NOT NULL REFERENCES measures.measure(measure_id) ON DELETE CASCADE,
    source_system       TEXT        NOT NULL,
    query_expression    TEXT,
    refresh_frequency   TEXT,
    last_refreshed_at   TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE measures.measure_source_definition IS 'Source configuration for CALCULATED and SYSTEM measure types.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE measures.measure_entry (
    entry_id            UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    measure_id          UUID        NOT NULL REFERENCES measures.measure(measure_id),
    actual_value        NUMERIC(18,4) NOT NULL,
    target_value        NUMERIC(18,4),
    variance_pct        NUMERIC(8,2),                   -- computed by application layer
    rag_status          TEXT        CHECK (rag_status IN ('GREEN','AMBER','RED')),
    entry_date          DATE        NOT NULL,
    shift               TEXT,
    entered_by          UUID,                           -- soft FK → identity.user_account
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_entry_measure_date_shift UNIQUE (tenant_id, measure_id, entry_date, shift)
);

COMMENT ON TABLE measures.measure_entry IS 'Daily KPI actuals. variance_pct computed by app. rag_status computed via RAGCalculator.';

-- ══════════════════════════════════════════════════════════════
-- STEP 11: GOVERNANCE SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE governance.approval_request (
    approval_request_id UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    object_type         TEXT        NOT NULL,           -- 'SOP','PFC','PROCESS','MEASURE','ROLE_SHEET'
    object_id           UUID        NOT NULL,
    workflow_policy     TEXT,
    status              TEXT        NOT NULL DEFAULT 'PENDING_REVIEW'
                        CHECK (status IN (
                            'PENDING_REVIEW','PENDING_APPROVAL','APPROVED','REJECTED','WITHDRAWN'
                        )),
    submitted_by        UUID        NOT NULL,           -- soft FK → identity.user_account
    submitted_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at        TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE governance.approval_request IS 'Governance workflow orchestration. One row per submission. Governance service is the sole writer.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE governance.approval_step (
    approval_step_id        UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    approval_request_id     UUID        NOT NULL REFERENCES governance.approval_request(approval_request_id) ON DELETE CASCADE,
    sequence                INTEGER     NOT NULL,
    step_type               TEXT        NOT NULL
                            CHECK (step_type IN ('REVIEW','APPROVE','ACKNOWLEDGE')),
    required_position_id    UUID,                       -- soft FK → roles.position
    assigned_person_id      UUID,                       -- soft FK → assignments.person
    status                  TEXT        NOT NULL DEFAULT 'PENDING'
                            CHECK (status IN ('PENDING','ACTIVE','COMPLETED','SKIPPED')),
    decision                TEXT        CHECK (decision IN ('APPROVE','REJECT','REQUEST_CHANGES')),
    comments                TEXT,
    decision_at             TIMESTAMPTZ,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE governance.approval_step IS 'Individual step in multi-step approval workflow. Steps are sequential by sequence column.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE governance.revision_request (
    revision_request_id UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    object_type         TEXT        NOT NULL,
    object_id           UUID        NOT NULL,
    reason_type         TEXT,
    reason_text         TEXT,
    initiated_by        UUID,                           -- soft FK → identity.user_account
    status              TEXT        NOT NULL DEFAULT 'OPEN'
                        CHECK (status IN (
                            'OPEN','DRAFT_CREATED','UNDER_REVIEW','APPROVED','REJECTED','CLOSED'
                        )),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE governance.revision_request IS 'Tracks governed changes to EFFECTIVE standards. No open revision + no open approval = can activate.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE governance.impact_analysis (
    impact_analysis_id  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    source_object_type  TEXT        NOT NULL,
    source_object_id    UUID        NOT NULL,
    highest_severity    TEXT        CHECK (highest_severity IN (
                            'INFORMATIONAL','REVIEW_REQUIRED','APPROVAL_REQUIRED','ACTIVATION_BLOCKED'
                        )),
    status              TEXT        NOT NULL DEFAULT 'GENERATED'
                        CHECK (status IN ('GENERATED','REVIEWED','CLOSED')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE governance.impact_analysis IS 'Impact analysis results per object change. ACTIVATION_BLOCKED highest severity prevents activation.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE governance.impact_analysis_item (
    id                      UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    impact_analysis_id      UUID        NOT NULL REFERENCES governance.impact_analysis(impact_analysis_id) ON DELETE CASCADE,
    target_object_type      TEXT        NOT NULL,
    target_object_id        UUID        NOT NULL,
    severity                TEXT        NOT NULL
                            CHECK (severity IN (
                                'INFORMATIONAL','REVIEW_REQUIRED','APPROVAL_REQUIRED','ACTIVATION_BLOCKED'
                            )),
    action_required         TEXT,
    blocking_flag           BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ══════════════════════════════════════════════════════════════
-- STEP 12: OPERATIONS SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE operations.abnormality (
    abnormality_id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    title                   TEXT        NOT NULL,
    description             TEXT,
    department_id           UUID,                       -- soft FK → org.organization_unit
    raised_by               UUID,                       -- soft FK → identity.user_account
    stage                   TEXT        NOT NULL DEFAULT 'RAISED'
                            CHECK (stage IN (
                                'RAISED','AI_CLASSIFIED','VERIFIED','OPEN_RCA',
                                'RCA_SUBMITTED','ACTIONS_ASSIGNED','ACTIONS_COMPLETED',
                                'ACTIONS_VERIFIED','SOP_LINKED','CLOSED'
                            )),
    severity                TEXT        NOT NULL DEFAULT 'MEDIUM'
                            CHECK (severity IN ('CRITICAL','HIGH','MEDIUM','LOW')),
    rca_method              TEXT        CHECK (rca_method IN ('FIVE_WHY','FISHBONE')),
    rca_data_json           JSONB,
    ai_classification_json  JSONB,
    linked_sop_id           UUID,                       -- soft FK → standards.sop
    closed_at               TIMESTAMPTZ,
    active_flag             BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no              INTEGER     NOT NULL DEFAULT 1,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE operations.abnormality IS '10-stage abnormality resolution workflow. Stage transitions validated by StageValidator.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE operations.corrective_action (
    action_id           UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    abnormality_id      UUID        NOT NULL REFERENCES operations.abnormality(abnormality_id) ON DELETE CASCADE,
    title               TEXT        NOT NULL,
    description         TEXT,
    assigned_to         UUID,                           -- soft FK → assignments.person
    due_date            DATE,
    status              TEXT        NOT NULL DEFAULT 'OPEN'
                        CHECK (status IN ('OPEN','IN_PROGRESS','COMPLETED','VERIFIED')),
    completed_at        TIMESTAMPTZ,
    verified_at         TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE operations.pdca_cycle (
    pdca_id                 UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    title                   TEXT        NOT NULL,
    plan_description        TEXT,
    do_description          TEXT,
    check_description       TEXT,
    act_description         TEXT,
    linked_abnormality_id   UUID        REFERENCES operations.abnormality(abnormality_id),
    status                  TEXT        NOT NULL DEFAULT 'PLAN'
                            CHECK (status IN ('PLAN','DO','CHECK','ACT','CLOSED')),
    owner_id                UUID,                       -- soft FK → assignments.person
    active_flag             BOOLEAN     NOT NULL DEFAULT TRUE,
    version_no              INTEGER     NOT NULL DEFAULT 1,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE operations.cadence_meeting (
    meeting_id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    meeting_date        DATE        NOT NULL,
    shift               TEXT,
    site_id             UUID,                           -- soft FK → org.organization_unit
    department_id       UUID,                           -- soft FK → org.organization_unit
    meeting_type        TEXT        NOT NULL DEFAULT 'DMC'
                        CHECK (meeting_type IN ('DMC','FACILITIES','HR')),
    status              TEXT        NOT NULL DEFAULT 'IN_PROGRESS'
                        CHECK (status IN ('IN_PROGRESS','CLOSED')),
    started_by          UUID,                           -- soft FK → identity.user_account
    started_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    closed_at           TIMESTAMPTZ,
    duration_minutes    INTEGER,
    notes               TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE operations.meeting_signoff (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    meeting_id          UUID        NOT NULL REFERENCES operations.cadence_meeting(meeting_id) ON DELETE CASCADE,
    position_id         UUID        NOT NULL,           -- soft FK → roles.position
    person_id           UUID,                           -- soft FK → assignments.person
    signed_at           TIMESTAMPTZ,
    is_required         BOOLEAN     NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE operations.meeting_action (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    meeting_id          UUID        NOT NULL REFERENCES operations.cadence_meeting(meeting_id) ON DELETE CASCADE,
    description         TEXT        NOT NULL,
    assigned_to         UUID,                           -- soft FK → assignments.person
    due_date            DATE,
    status              TEXT        NOT NULL DEFAULT 'OPEN'
                        CHECK (status IN ('OPEN','COMPLETED')),
    completed_at        TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ══════════════════════════════════════════════════════════════
-- STEP 13: CONFIG SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE config.tenant_configuration (
    config_id           UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    module              TEXT        NOT NULL,
    config_key          TEXT        NOT NULL,
    config_value_json   JSONB       NOT NULL,
    updated_by          UUID,                           -- soft FK → identity.user_account
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_config_tenant_module_key UNIQUE (tenant_id, module, config_key)
);

COMMENT ON TABLE config.tenant_configuration IS 'Per-tenant feature toggles and governance policies. Drives Configuration Engine behavior.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE config.context_dimension_configuration (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    dimension_name      TEXT        NOT NULL,           -- 'site_id','department_id','shift', etc.
    enabled_flag        BOOLEAN     NOT NULL DEFAULT TRUE,
    required_flag       BOOLEAN     NOT NULL DEFAULT FALSE,
    display_order       INTEGER     NOT NULL DEFAULT 0,
    validation_rule_json JSONB,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_ctx_dim_tenant UNIQUE (tenant_id, dimension_name)
);

COMMENT ON TABLE config.context_dimension_configuration IS 'Controls which org context dimensions are visible and required per tenant.';

-- ══════════════════════════════════════════════════════════════
-- STEP 14: AUDIT SCHEMA TABLES
-- ══════════════════════════════════════════════════════════════

CREATE TABLE audit.audit_event (
    audit_event_id      UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    event_type          TEXT        NOT NULL,
    aggregate_type      TEXT        NOT NULL,
    aggregate_id        UUID        NOT NULL,
    actor_id            UUID,
    correlation_id      UUID,
    request_id          UUID,
    payload_json        JSONB       NOT NULL DEFAULT '{}',
    occurred_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE audit.audit_event IS 'Immutable audit trail. Every state change writes here via BackgroundTask. Never updated or deleted.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE audit.object_change_log (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    object_type         TEXT        NOT NULL,
    object_id           UUID        NOT NULL,
    field_name          TEXT        NOT NULL,
    old_value_json      JSONB,
    new_value_json      JSONB,
    changed_by          UUID,                           -- soft FK → identity.user_account
    changed_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    reason_code         TEXT
);

COMMENT ON TABLE audit.object_change_log IS 'Field-level change history for governed objects. Supplements audit_event with granular diff data.';

-- ─────────────────────────────────────────────────────────────

CREATE TABLE audit.processed_event (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    event_id            UUID        NOT NULL,
    consumer_name       TEXT        NOT NULL,
    processed_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_processed_event UNIQUE (tenant_id, event_id, consumer_name)
);

COMMENT ON TABLE audit.processed_event IS 'Idempotency table. Prevents duplicate event processing. Check before processing, insert after.';

-- ══════════════════════════════════════════════════════════════
-- STEP 15: NOTIFICATIONS SCHEMA TABLE
-- ══════════════════════════════════════════════════════════════

CREATE TABLE notifications.notification_queue (
    notification_id     UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    type                TEXT        NOT NULL,
    target_person_id    UUID,                           -- soft FK → assignments.person
    channel             TEXT        NOT NULL DEFAULT 'IN_APP'
                        CHECK (channel IN ('IN_APP','EMAIL')),
    title               TEXT        NOT NULL,
    body                TEXT,
    payload_json        JSONB       NOT NULL DEFAULT '{}',
    status              TEXT        NOT NULL DEFAULT 'QUEUED'
                        CHECK (status IN ('QUEUED','SENT','READ','FAILED')),
    read_at             TIMESTAMPTZ,
    retry_count         INTEGER     NOT NULL DEFAULT 0,
    last_error          TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE notifications.notification_queue IS 'In-app and email notification delivery queue with retry tracking.';

-- ══════════════════════════════════════════════════════════════
-- STEP 16: EVENTS SCHEMA TABLE (Outbox Pattern)
-- ══════════════════════════════════════════════════════════════

CREATE TABLE events.domain_event_outbox (
    event_id            UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    event_type          TEXT        NOT NULL,
    producer_service    TEXT        NOT NULL,
    aggregate_type      TEXT        NOT NULL,
    aggregate_id        UUID        NOT NULL,
    payload             JSONB       NOT NULL,
    status              TEXT        NOT NULL DEFAULT 'PENDING'
                        CHECK (status IN ('PENDING','DELIVERED','FAILED')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    delivered_at        TIMESTAMPTZ,
    retry_count         INTEGER     NOT NULL DEFAULT 0,
    last_error          TEXT
);

COMMENT ON TABLE events.domain_event_outbox IS 'Outbox pattern table. Domain events written here IN SAME TRANSACTION as business data. Background worker delivers them.';

-- ══════════════════════════════════════════════════════════════
-- STEP 17: ALL INDEXES
-- ══════════════════════════════════════════════════════════════

-- identity schema
CREATE INDEX ix_user_tenant_email       ON identity.user_account   (tenant_id, email);
CREATE INDEX ix_user_tenant_status      ON identity.user_account   (tenant_id, status);
CREATE INDEX ix_user_tenant_role        ON identity.user_account   (tenant_id, role);
CREATE INDEX ix_refresh_token_hash      ON identity.refresh_token  (token_hash);
CREATE INDEX ix_refresh_user            ON identity.refresh_token  (user_id);

-- org schema
CREATE INDEX ix_ou_tenant_parent        ON org.organization_unit   (tenant_id, parent_org_unit_id);
CREATE INDEX ix_ou_tenant_type          ON org.organization_unit   (tenant_id, type);
CREATE INDEX ix_ou_tenant_active        ON org.organization_unit   (tenant_id, active_flag);
CREATE INDEX ix_ou_search               ON org.organization_unit   USING GIN (to_tsvector('english', name || ' ' || code));
CREATE INDEX ix_orghead_unit            ON org.organization_head   (tenant_id, org_unit_id);

-- roles schema
CREATE INDEX ix_pos_tenant_org          ON roles.position          (tenant_id, org_unit_id);
CREATE INDEX ix_pos_tenant_active       ON roles.position          (tenant_id, active_flag);
CREATE INDEX ix_pos_search              ON roles.position          USING GIN (to_tsvector('english', name || ' ' || code));
CREATE INDEX ix_rs_tenant_level         ON roles.role_sheet        (tenant_id, level);
CREATE INDEX ix_rs_tenant_position      ON roles.role_sheet        (tenant_id, position_id);
CREATE INDEX ix_rs_tenant_status        ON roles.role_sheet        (tenant_id, status);
CREATE INDEX ix_rs_authority_json       ON roles.role_sheet        USING GIN (authority_matrix_json);
CREATE INDEX ix_rs_resp_sheet           ON roles.role_sheet_responsibility (role_sheet_id);
CREATE INDEX ix_rs_proc_ref             ON roles.role_sheet_process_ref    (role_sheet_id);

-- assignments schema
CREATE INDEX ix_person_tenant_status    ON assignments.person      (tenant_id, status);
CREATE INDEX ix_person_tenant_active    ON assignments.person      (tenant_id, active_flag);
CREATE INDEX ix_person_search           ON assignments.person      USING GIN (to_tsvector('english', full_name || ' ' || employee_code || ' ' || email));
CREATE INDEX ix_assign_tenant_position  ON assignments.assignment  (tenant_id, position_id, status);
CREATE INDEX ix_assign_tenant_person    ON assignments.assignment  (tenant_id, person_id);
CREATE INDEX ix_assign_tenant_active    ON assignments.assignment  (tenant_id, active_flag);
CREATE INDEX ix_assign_effective        ON assignments.assignment  (tenant_id, effective_from, effective_to);
CREATE INDEX ix_actx_assignment         ON assignments.assignment_context (assignment_id);
CREATE INDEX ix_actx_dimension          ON assignments.assignment_context (tenant_id, dimension, dimension_value);
CREATE INDEX ix_delegation_source       ON assignments.delegation  (tenant_id, source_person_id);
CREATE INDEX ix_delegation_delegate     ON assignments.delegation  (tenant_id, delegate_person_id);

-- processes schema
CREATE INDEX ix_proc_tenant_owner       ON processes.process       (tenant_id, owner_position_id);
CREATE INDEX ix_proc_tenant_status      ON processes.process       (tenant_id, status);
CREATE INDEX ix_proc_tenant_crit        ON processes.process       (tenant_id, criticality);
CREATE INDEX ix_proc_search             ON processes.process       USING GIN (to_tsvector('english', name || ' ' || code));
CREATE INDEX ix_proc_part               ON processes.process_participant (tenant_id, process_id);

-- standards schema
CREATE INDEX ix_pfc_tenant_process      ON standards.pfc           (tenant_id, process_id);
CREATE INDEX ix_pfc_tenant_status       ON standards.pfc           (tenant_id, status);
CREATE INDEX ix_pfcnode_pfc             ON standards.pfc_node      (pfc_id);
CREATE INDEX ix_pfcnode_type            ON standards.pfc_node      (pfc_id, node_type);
CREATE INDEX ix_pfcconn_pfc             ON standards.pfc_connector (pfc_id);
CREATE INDEX ix_pfcconn_from            ON standards.pfc_connector (from_node_id);
CREATE INDEX ix_pfcconn_to              ON standards.pfc_connector (to_node_id);
CREATE INDEX ix_sop_tenant_process      ON standards.sop           (tenant_id, process_id);
CREATE INDEX ix_sop_tenant_status       ON standards.sop           (tenant_id, status);
CREATE INDEX ix_sop_tenant_owner        ON standards.sop           (tenant_id, owner_position_id);
CREATE INDEX ix_sop_tenant_active       ON standards.sop           (tenant_id, active_flag);
CREATE INDEX ix_sop_search              ON standards.sop           USING GIN (to_tsvector('english', title || ' ' || code));
CREATE INDEX ix_sopstep_sop             ON standards.sop_step      (sop_id);
CREATE INDEX ix_sopstep_critical        ON standards.sop_step      (sop_id, critical_flag);
CREATE INDEX ix_stdver_object           ON standards.standard_version (tenant_id, object_type, object_id);
CREATE INDEX ix_stdver_snapshot         ON standards.standard_version USING GIN (snapshot_payload_json);
CREATE INDEX ix_stddep_source           ON standards.standard_dependency_reference (tenant_id, source_object_type, source_object_id);
CREATE INDEX ix_stddep_target           ON standards.standard_dependency_reference (tenant_id, target_object_type, target_object_id);
CREATE INDEX ix_attach_object           ON standards.standard_attachment (tenant_id, object_type, object_id);

-- measures schema
CREATE INDEX ix_measure_tenant_type     ON measures.measure        (tenant_id, measure_type);
CREATE INDEX ix_measure_tenant_status   ON measures.measure        (tenant_id, status);
CREATE INDEX ix_measure_tenant_owner    ON measures.measure        (tenant_id, owner_position_id);
CREATE INDEX ix_measure_search          ON measures.measure        USING GIN (to_tsvector('english', name || ' ' || code));
CREATE INDEX ix_mlink_measure           ON measures.measure_link   (tenant_id, measure_id);
CREATE INDEX ix_mlink_object            ON measures.measure_link   (tenant_id, linked_object_type, linked_object_id);
CREATE INDEX ix_mtarget_measure         ON measures.measure_target (tenant_id, measure_id);
CREATE INDEX ix_entry_measure_date      ON measures.measure_entry  (tenant_id, measure_id, entry_date);
CREATE INDEX ix_entry_rag_date          ON measures.measure_entry  (tenant_id, rag_status, entry_date);
CREATE INDEX ix_entry_date_shift        ON measures.measure_entry  (tenant_id, entry_date, shift);

-- governance schema
CREATE INDEX ix_appreq_tenant_status    ON governance.approval_request (tenant_id, status);
CREATE INDEX ix_appreq_object           ON governance.approval_request (tenant_id, object_type, object_id);
CREATE INDEX ix_appreq_submitted        ON governance.approval_request (tenant_id, submitted_at DESC);
CREATE INDEX ix_appstep_request         ON governance.approval_step    (approval_request_id);
CREATE INDEX ix_appstep_assigned        ON governance.approval_step    (tenant_id, assigned_person_id, status);
CREATE INDEX ix_revreq_object           ON governance.revision_request (tenant_id, object_type, object_id);
CREATE INDEX ix_revreq_status           ON governance.revision_request (tenant_id, status);
CREATE INDEX ix_impact_source           ON governance.impact_analysis  (tenant_id, source_object_type, source_object_id);
CREATE INDEX ix_impact_severity         ON governance.impact_analysis  (tenant_id, highest_severity);
CREATE INDEX ix_impitem_analysis        ON governance.impact_analysis_item (impact_analysis_id);
CREATE INDEX ix_impitem_severity        ON governance.impact_analysis_item (tenant_id, severity, blocking_flag);

-- operations schema
CREATE INDEX ix_abn_tenant_stage        ON operations.abnormality  (tenant_id, stage);
CREATE INDEX ix_abn_tenant_severity     ON operations.abnormality  (tenant_id, severity);
CREATE INDEX ix_abn_tenant_dept         ON operations.abnormality  (tenant_id, department_id);
CREATE INDEX ix_abn_tenant_active       ON operations.abnormality  (tenant_id, active_flag);
CREATE INDEX ix_ca_abnormality          ON operations.corrective_action (abnormality_id);
CREATE INDEX ix_ca_status               ON operations.corrective_action (tenant_id, status);
CREATE INDEX ix_cadence_tenant_date     ON operations.cadence_meeting   (tenant_id, meeting_date);
CREATE INDEX ix_cadence_tenant_dept     ON operations.cadence_meeting   (tenant_id, department_id);
CREATE INDEX ix_cadence_status          ON operations.cadence_meeting   (tenant_id, status);
CREATE INDEX ix_signoff_meeting         ON operations.meeting_signoff   (meeting_id);
CREATE INDEX ix_maction_meeting         ON operations.meeting_action    (meeting_id);

-- config schema
CREATE INDEX ix_cfg_tenant_module       ON config.tenant_configuration  (tenant_id, module);
CREATE INDEX ix_ctxdim_tenant           ON config.context_dimension_configuration (tenant_id);

-- audit schema
CREATE INDEX ix_audit_tenant_aggregate  ON audit.audit_event       (tenant_id, aggregate_type, aggregate_id);
CREATE INDEX ix_audit_tenant_occurred   ON audit.audit_event       (tenant_id, occurred_at DESC);
CREATE INDEX ix_audit_tenant_actor      ON audit.audit_event       (tenant_id, actor_id);
CREATE INDEX ix_audit_tenant_type       ON audit.audit_event       (tenant_id, event_type);
CREATE INDEX ix_chglog_object           ON audit.object_change_log (tenant_id, object_type, object_id);
CREATE INDEX ix_chglog_changed_at       ON audit.object_change_log (tenant_id, changed_at DESC);
CREATE INDEX ix_processed_event         ON audit.processed_event   (tenant_id, event_id, consumer_name);

-- notifications schema
CREATE INDEX ix_notif_person_status     ON notifications.notification_queue (tenant_id, target_person_id, status);
CREATE INDEX ix_notif_created           ON notifications.notification_queue (tenant_id, created_at DESC);
CREATE INDEX ix_notif_status            ON notifications.notification_queue (tenant_id, status);

-- events schema
CREATE INDEX ix_outbox_status_created   ON events.domain_event_outbox (status, created_at);
CREATE INDEX ix_outbox_tenant_aggregate ON events.domain_event_outbox (tenant_id, aggregate_type, aggregate_id);

-- ══════════════════════════════════════════════════════════════
-- STEP 18: PARTIAL INDEXES (performance optimization)
-- ══════════════════════════════════════════════════════════════

CREATE INDEX ix_user_active_only        ON identity.user_account   (tenant_id, role)
    WHERE active_flag = TRUE;

CREATE INDEX ix_ou_active_only          ON org.organization_unit   (tenant_id, type)
    WHERE active_flag = TRUE;

CREATE INDEX ix_pos_active_only         ON roles.position          (tenant_id, org_unit_id)
    WHERE active_flag = TRUE;

CREATE INDEX ix_assign_active_only      ON assignments.assignment  (tenant_id, position_id)
    WHERE status = 'ACTIVE' AND active_flag = TRUE;

CREATE INDEX ix_sop_effective_only      ON standards.sop           (tenant_id, owner_position_id)
    WHERE status = 'EFFECTIVE' AND active_flag = TRUE;

CREATE INDEX ix_measure_published_only  ON measures.measure        (tenant_id, measure_type)
    WHERE status = 'PUBLISHED' AND active_flag = TRUE;

CREATE INDEX ix_approval_pending_only   ON governance.approval_request (tenant_id, submitted_at)
    WHERE status IN ('PENDING_REVIEW', 'PENDING_APPROVAL');

CREATE INDEX ix_notif_unread_only       ON notifications.notification_queue (tenant_id, target_person_id)
    WHERE status = 'QUEUED';

CREATE INDEX ix_outbox_pending_only     ON events.domain_event_outbox (created_at)
    WHERE status = 'PENDING';

CREATE INDEX ix_abn_open_only           ON operations.abnormality  (tenant_id, stage, severity)
    WHERE stage <> 'CLOSED' AND active_flag = TRUE;

-- ══════════════════════════════════════════════════════════════
-- STEP 19: AUTO-UPDATE TRIGGERS (updated_at)
-- ══════════════════════════════════════════════════════════════

CREATE TRIGGER trg_user_updated_at
    BEFORE UPDATE ON identity.user_account
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_ou_updated_at
    BEFORE UPDATE ON org.organization_unit
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_pos_updated_at
    BEFORE UPDATE ON roles.position
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_rs_updated_at
    BEFORE UPDATE ON roles.role_sheet
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_person_updated_at
    BEFORE UPDATE ON assignments.person
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_assign_updated_at
    BEFORE UPDATE ON assignments.assignment
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_overlay_updated_at
    BEFORE UPDATE ON assignments.responsibility_overlay
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_process_updated_at
    BEFORE UPDATE ON processes.process
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_pfc_updated_at
    BEFORE UPDATE ON standards.pfc
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_pfcnode_updated_at
    BEFORE UPDATE ON standards.pfc_node
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_sop_updated_at
    BEFORE UPDATE ON standards.sop
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_sopstep_updated_at
    BEFORE UPDATE ON standards.sop_step
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_measure_updated_at
    BEFORE UPDATE ON measures.measure
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_mtarget_updated_at
    BEFORE UPDATE ON measures.measure_target
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_entry_updated_at
    BEFORE UPDATE ON measures.measure_entry
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_appstep_updated_at
    BEFORE UPDATE ON governance.approval_step
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_revreq_updated_at
    BEFORE UPDATE ON governance.revision_request
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_abn_updated_at
    BEFORE UPDATE ON operations.abnormality
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_ca_updated_at
    BEFORE UPDATE ON operations.corrective_action
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_pdca_updated_at
    BEFORE UPDATE ON operations.pdca_cycle
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_cadence_updated_at
    BEFORE UPDATE ON operations.cadence_meeting
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_cfg_updated_at
    BEFORE UPDATE ON config.tenant_configuration
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_ctxdim_updated_at
    BEFORE UPDATE ON config.context_dimension_configuration
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER trg_notif_updated_at
    BEFORE UPDATE ON notifications.notification_queue
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- ══════════════════════════════════════════════════════════════
-- STEP 20: ROW LEVEL SECURITY (RLS)
-- ══════════════════════════════════════════════════════════════
-- Application sets: SET LOCAL app.tenant_id = '{uuid}' per transaction

ALTER TABLE identity.user_account               ENABLE ROW LEVEL SECURITY;
ALTER TABLE org.organization_unit               ENABLE ROW LEVEL SECURITY;
ALTER TABLE org.organization_head               ENABLE ROW LEVEL SECURITY;
ALTER TABLE roles.position                      ENABLE ROW LEVEL SECURITY;
ALTER TABLE roles.role_sheet                    ENABLE ROW LEVEL SECURITY;
ALTER TABLE roles.role_sheet_responsibility     ENABLE ROW LEVEL SECURITY;
ALTER TABLE roles.role_sheet_process_ref        ENABLE ROW LEVEL SECURITY;
ALTER TABLE roles.role_sheet_measure_ref        ENABLE ROW LEVEL SECURITY;
ALTER TABLE assignments.person                  ENABLE ROW LEVEL SECURITY;
ALTER TABLE assignments.assignment              ENABLE ROW LEVEL SECURITY;
ALTER TABLE assignments.assignment_context      ENABLE ROW LEVEL SECURITY;
ALTER TABLE assignments.responsibility_overlay  ENABLE ROW LEVEL SECURITY;
ALTER TABLE assignments.delegation              ENABLE ROW LEVEL SECURITY;
ALTER TABLE processes.process                   ENABLE ROW LEVEL SECURITY;
ALTER TABLE processes.sub_process               ENABLE ROW LEVEL SECURITY;
ALTER TABLE processes.process_participant       ENABLE ROW LEVEL SECURITY;
ALTER TABLE processes.process_applicability     ENABLE ROW LEVEL SECURITY;
ALTER TABLE standards.pfc                       ENABLE ROW LEVEL SECURITY;
ALTER TABLE standards.pfc_node                  ENABLE ROW LEVEL SECURITY;
ALTER TABLE standards.pfc_connector             ENABLE ROW LEVEL SECURITY;
ALTER TABLE standards.sop                       ENABLE ROW LEVEL SECURITY;
ALTER TABLE standards.sop_step                  ENABLE ROW LEVEL SECURITY;
ALTER TABLE standards.standard_attachment       ENABLE ROW LEVEL SECURITY;
ALTER TABLE standards.standard_version          ENABLE ROW LEVEL SECURITY;
ALTER TABLE standards.standard_dependency_reference ENABLE ROW LEVEL SECURITY;
ALTER TABLE measures.measure                    ENABLE ROW LEVEL SECURITY;
ALTER TABLE measures.measure_link               ENABLE ROW LEVEL SECURITY;
ALTER TABLE measures.measure_target             ENABLE ROW LEVEL SECURITY;
ALTER TABLE measures.measure_threshold          ENABLE ROW LEVEL SECURITY;
ALTER TABLE measures.measure_source_definition  ENABLE ROW LEVEL SECURITY;
ALTER TABLE measures.measure_entry              ENABLE ROW LEVEL SECURITY;
ALTER TABLE governance.approval_request         ENABLE ROW LEVEL SECURITY;
ALTER TABLE governance.approval_step            ENABLE ROW LEVEL SECURITY;
ALTER TABLE governance.revision_request         ENABLE ROW LEVEL SECURITY;
ALTER TABLE governance.impact_analysis          ENABLE ROW LEVEL SECURITY;
ALTER TABLE governance.impact_analysis_item     ENABLE ROW LEVEL SECURITY;
ALTER TABLE operations.abnormality              ENABLE ROW LEVEL SECURITY;
ALTER TABLE operations.corrective_action        ENABLE ROW LEVEL SECURITY;
ALTER TABLE operations.pdca_cycle               ENABLE ROW LEVEL SECURITY;
ALTER TABLE operations.cadence_meeting          ENABLE ROW LEVEL SECURITY;
ALTER TABLE operations.meeting_signoff          ENABLE ROW LEVEL SECURITY;
ALTER TABLE operations.meeting_action           ENABLE ROW LEVEL SECURITY;
ALTER TABLE config.tenant_configuration         ENABLE ROW LEVEL SECURITY;
ALTER TABLE config.context_dimension_configuration ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit.audit_event                   ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit.object_change_log             ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit.processed_event               ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications.notification_queue    ENABLE ROW LEVEL SECURITY;
ALTER TABLE events.domain_event_outbox          ENABLE ROW LEVEL SECURITY;

-- Create isolation policy per table (macro pattern)
DO $$
DECLARE
    tbl TEXT;
    schema_tbl TEXT[] := ARRAY[
        'identity.user_account', 'org.organization_unit', 'org.organization_head',
        'roles.position', 'roles.role_sheet', 'roles.role_sheet_responsibility',
        'roles.role_sheet_process_ref', 'roles.role_sheet_measure_ref',
        'assignments.person', 'assignments.assignment', 'assignments.assignment_context',
        'assignments.responsibility_overlay', 'assignments.delegation',
        'processes.process', 'processes.sub_process',
        'processes.process_participant', 'processes.process_applicability',
        'standards.pfc', 'standards.pfc_node', 'standards.pfc_connector',
        'standards.sop', 'standards.sop_step', 'standards.standard_attachment',
        'standards.standard_version', 'standards.standard_dependency_reference',
        'measures.measure', 'measures.measure_link', 'measures.measure_target',
        'measures.measure_threshold', 'measures.measure_source_definition',
        'measures.measure_entry',
        'governance.approval_request', 'governance.approval_step',
        'governance.revision_request', 'governance.impact_analysis',
        'governance.impact_analysis_item',
        'operations.abnormality', 'operations.corrective_action',
        'operations.pdca_cycle', 'operations.cadence_meeting',
        'operations.meeting_signoff', 'operations.meeting_action',
        'config.tenant_configuration', 'config.context_dimension_configuration',
        'audit.audit_event', 'audit.object_change_log', 'audit.processed_event',
        'notifications.notification_queue', 'events.domain_event_outbox'
    ];
BEGIN
    FOREACH tbl IN ARRAY schema_tbl LOOP
        EXECUTE format(
            'CREATE POLICY tenant_isolation ON %s
             USING (tenant_id = public.current_tenant_id())',
            tbl
        );
        EXECUTE format('ALTER TABLE %s FORCE ROW LEVEL SECURITY', tbl);
    END LOOP;
END $$;

-- ══════════════════════════════════════════════════════════════
-- STEP 21: READ MODEL PROJECTION TABLES
-- ══════════════════════════════════════════════════════════════
-- Denormalized tables for fast reads. Updated by event consumers.

CREATE TABLE audit.effective_owner_projection (
    id                      UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id               UUID        NOT NULL,
    object_type             TEXT        NOT NULL,
    object_id               UUID        NOT NULL,
    owner_position_id       UUID,
    owner_position_code     TEXT,
    owner_position_name     TEXT,
    resolved_person_id      UUID,
    resolved_person_name    TEXT,
    resolved_person_email   TEXT,
    context_map_json        JSONB,
    resolution_status       TEXT        NOT NULL
                            CHECK (resolution_status IN ('RESOLVED','OWNERSHIP_GAP','AMBIGUOUS')),
    last_updated            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_owner_proj UNIQUE (tenant_id, object_type, object_id)
);

CREATE INDEX ix_owner_proj_tenant     ON audit.effective_owner_projection (tenant_id, resolution_status);
CREATE INDEX ix_owner_proj_position   ON audit.effective_owner_projection (tenant_id, owner_position_id);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE audit.standard_lineage_projection (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    process_id          UUID,
    process_code        TEXT,
    process_name        TEXT,
    process_status      TEXT,
    pfc_id              UUID,
    pfc_code            TEXT,
    pfc_status          TEXT,
    sop_id              UUID,
    sop_code            TEXT,
    sop_title           TEXT,
    sop_status          TEXT,
    sop_step_id         UUID,
    sop_step_title      TEXT,
    sop_step_sequence   INTEGER,
    measure_id          UUID,
    measure_code        TEXT,
    measure_name        TEXT,
    measure_type        TEXT,
    measure_status      TEXT,
    last_updated        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX ix_lineage_tenant_sop    ON audit.standard_lineage_projection (tenant_id, sop_id);
CREATE INDEX ix_lineage_tenant_proc   ON audit.standard_lineage_projection (tenant_id, process_id);
CREATE INDEX ix_lineage_tenant_meas   ON audit.standard_lineage_projection (tenant_id, measure_id);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE audit.approval_workbench_projection (
    id                          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id                   UUID        NOT NULL,
    approval_request_id         UUID        NOT NULL UNIQUE,
    object_type                 TEXT,
    object_id                   UUID,
    object_code                 TEXT,
    object_title                TEXT,
    submitted_by_name           TEXT,
    submitted_at                TIMESTAMPTZ,
    current_step_type           TEXT,
    current_step_sequence       INTEGER,
    assigned_to_person_id       UUID,
    assigned_to_person_name     TEXT,
    status                      TEXT,
    highest_impact_severity     TEXT,
    days_pending                INTEGER,
    last_updated                TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX ix_workbench_assigned    ON audit.approval_workbench_projection (tenant_id, assigned_to_person_id, status);
CREATE INDEX ix_workbench_status      ON audit.approval_workbench_projection (tenant_id, status);

-- ─────────────────────────────────────────────────────────────

CREATE TABLE audit.search_index_projection (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           UUID        NOT NULL,
    object_type         TEXT        NOT NULL,
    object_id           UUID        NOT NULL,
    searchable_text     TSVECTOR    NOT NULL,
    object_code         TEXT,
    object_title        TEXT,
    status              TEXT,
    owner_position_id   UUID,
    last_updated        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_search_object UNIQUE (tenant_id, object_type, object_id)
);

CREATE INDEX ix_search_fts            ON audit.search_index_projection USING GIN (searchable_text);
CREATE INDEX ix_search_tenant_type    ON audit.search_index_projection (tenant_id, object_type);

-- ══════════════════════════════════════════════════════════════
-- STEP 22: DEMO SEED DATA
-- ══════════════════════════════════════════════════════════════

DO $$
DECLARE
    v_tenant_id         UUID := '00000000-0000-0000-0000-000000000001';
    v_enterprise_id     UUID := gen_random_uuid();
    v_site_chennai      UUID := gen_random_uuid();
    v_dept_production   UUID := gen_random_uuid();
    v_dept_quality      UUID := gen_random_uuid();
    v_admin_user        UUID := gen_random_uuid();
    v_author_user       UUID := gen_random_uuid();
    v_reviewer_user     UUID := gen_random_uuid();
    v_operator_user     UUID := gen_random_uuid();
BEGIN
    -- ── Set RLS context for seed inserts
    PERFORM set_config('app.tenant_id', v_tenant_id::TEXT, TRUE);

    -- ── Demo tenant users (passwords are bcrypt of 'Admin@123')
    INSERT INTO identity.user_account (user_account_id, tenant_id, username, email, password_hash, role, status)
    VALUES
        (v_admin_user,    v_tenant_id, 'admin',    'admin@demo.com',    '$2b$12$LQv3c1yqBwEHoZ8TvZJY.OkEr1gWBjfXEaBi1KtjNLB2H4uCNcuIy', 'PLATFORM_ADMIN',    'ACTIVE'),
        (gen_random_uuid(),v_tenant_id,'orgadmin', 'orgadmin@demo.com', '$2b$12$LQv3c1yqBwEHoZ8TvZJY.OkEr1gWBjfXEaBi1KtjNLB2H4uCNcuIy', 'ORG_ADMIN',         'ACTIVE'),
        (gen_random_uuid(),v_tenant_id,'powner',   'processowner@demo.com','$2b$12$LQv3c1yqBwEHoZ8TvZJY.OkEr1gWBjfXEaBi1KtjNLB2H4uCNcuIy','PROCESS_OWNER',    'ACTIVE'),
        (v_author_user,   v_tenant_id, 'author',   'author@demo.com',   '$2b$12$LQv3c1yqBwEHoZ8TvZJY.OkEr1gWBjfXEaBi1KtjNLB2H4uCNcuIy', 'STANDARD_AUTHOR',   'ACTIVE'),
        (v_reviewer_user, v_tenant_id, 'reviewer', 'reviewer@demo.com', '$2b$12$LQv3c1yqBwEHoZ8TvZJY.OkEr1gWBjfXEaBi1KtjNLB2H4uCNcuIy', 'REVIEWER_APPROVER', 'ACTIVE'),
        (v_operator_user, v_tenant_id, 'operator', 'operator@demo.com', '$2b$12$LQv3c1yqBwEHoZ8TvZJY.OkEr1gWBjfXEaBi1KtjNLB2H4uCNcuIy', 'OPERATOR',          'ACTIVE');

    -- ── Org hierarchy
    INSERT INTO org.organization_unit (org_unit_id, tenant_id, code, name, type, parent_org_unit_id)
    VALUES
        (v_enterprise_id,   v_tenant_id, 'ENT-001',   'Precision Manufacturing Co.',  'ENTERPRISE', NULL),
        (v_site_chennai,    v_tenant_id, 'SITE-CHN',  'Chennai Site',                 'SITE',       v_enterprise_id),
        (v_dept_production, v_tenant_id, 'DEPT-PROD', 'Production Department',        'DEPARTMENT', v_site_chennai),
        (v_dept_quality,    v_tenant_id, 'DEPT-QC',   'Quality Control Department',   'DEPARTMENT', v_site_chennai),
        (gen_random_uuid(), v_tenant_id, 'DEPT-MAINT','Maintenance Department',       'DEPARTMENT', v_site_chennai),
        (gen_random_uuid(), v_tenant_id, 'DEPT-SAFE', 'Safety Department',            'DEPARTMENT', v_site_chennai),
        (gen_random_uuid(), v_tenant_id, 'LINE-L1',   'Production Line 1',            'LINE',       v_dept_production),
        (gen_random_uuid(), v_tenant_id, 'LINE-L2',   'Production Line 2',            'LINE',       v_dept_production),
        (gen_random_uuid(), v_tenant_id, 'SHIFT-DAY', 'Day Shift',                    'SHIFT',      v_dept_production),
        (gen_random_uuid(), v_tenant_id, 'SHIFT-NIGHT','Night Shift',                 'SHIFT',      v_dept_production);

    -- ── Context dimension configuration
    INSERT INTO config.context_dimension_configuration (tenant_id, dimension_name, enabled_flag, required_flag, display_order)
    VALUES
        (v_tenant_id, 'site_id',       TRUE,  TRUE,  1),
        (v_tenant_id, 'department_id', TRUE,  FALSE, 2),
        (v_tenant_id, 'line_id',       TRUE,  FALSE, 3),
        (v_tenant_id, 'shift',         TRUE,  FALSE, 4),
        (v_tenant_id, 'plant_id',      FALSE, FALSE, 5),
        (v_tenant_id, 'area_id',       FALSE, FALSE, 6),
        (v_tenant_id, 'product_family',FALSE, FALSE, 7);

    -- ── Default governance policies
    INSERT INTO config.tenant_configuration (tenant_id, module, config_key, config_value_json)
    VALUES
        (v_tenant_id, 'governance', 'require_reviewer_for_sop',          'true'),
        (v_tenant_id, 'governance', 'require_approver_for_sop',          'true'),
        (v_tenant_id, 'governance', 'require_measure_for_active_sop',    'false'),
        (v_tenant_id, 'governance', 'block_activation_on_ownership_gap', 'true'),
        (v_tenant_id, 'governance', 'require_primary_assignment',        'true'),
        (v_tenant_id, 'governance', 'require_backup_owner_critical',     'false'),
        (v_tenant_id, 'governance', 'allow_multiple_active_assignments', 'false'),
        (v_tenant_id, 'governance', 'require_pfc_for_sop',               'false'),
        (v_tenant_id, 'role_model', 'enable_person_overlay',             'true'),
        (v_tenant_id, 'role_model', 'enable_delegation',                 'true'),
        (v_tenant_id, 'role_model', 'enable_multi_level_role_sheets',    'true'),
        (v_tenant_id, 'ai',         'ai_provider',                       '"mock"'),
        (v_tenant_id, 'ai',         'enable_ai_features',                'true');

END $$;

-- ══════════════════════════════════════════════════════════════
-- STEP 23: GRANTS (application user access)
-- ══════════════════════════════════════════════════════════════

-- Create the application user (run as superuser)
-- CREATE USER dwm_app WITH PASSWORD 'your_app_password';

-- Grant schema usage
-- GRANT USAGE ON SCHEMA
--     identity, org, roles, assignments, processes,
--     standards, measures, governance, operations,
--     config, audit, notifications, events
-- TO dwm_app;

-- Grant table permissions
-- GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA
--     identity, org, roles, assignments, processes,
--     standards, measures, governance, operations,
--     config, notifications, events
-- TO dwm_app;

-- Audit schema: insert only (immutable records, no update)
-- GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA audit TO dwm_app;

-- Grant future tables automatically
-- ALTER DEFAULT PRIVILEGES IN SCHEMA
--     identity, org, roles, assignments, processes,
--     standards, measures, governance, operations,
--     config, audit, notifications, events
-- GRANT SELECT, INSERT, UPDATE ON TABLES TO dwm_app;

-- ══════════════════════════════════════════════════════════════
-- STEP 24: VERIFY SETUP
-- ══════════════════════════════════════════════════════════════

DO $$
DECLARE
    schema_count  INT;
    table_count   INT;
    index_count   INT;
    trigger_count INT;
    policy_count  INT;
BEGIN
    SELECT COUNT(*) INTO schema_count
    FROM information_schema.schemata
    WHERE schema_name IN (
        'identity','org','roles','assignments','processes',
        'standards','measures','governance','operations',
        'config','audit','notifications','events'
    );

    SELECT COUNT(*) INTO table_count
    FROM information_schema.tables
    WHERE table_schema IN (
        'identity','org','roles','assignments','processes',
        'standards','measures','governance','operations',
        'config','audit','notifications','events'
    ) AND table_type = 'BASE TABLE';

    SELECT COUNT(*) INTO index_count
    FROM pg_indexes
    WHERE schemaname IN (
        'identity','org','roles','assignments','processes',
        'standards','measures','governance','operations',
        'config','audit','notifications','events'
    );

    SELECT COUNT(*) INTO trigger_count
    FROM information_schema.triggers
    WHERE trigger_schema IN (
        'identity','org','roles','assignments','processes',
        'standards','measures','governance','operations'
    );

    SELECT COUNT(*) INTO policy_count
    FROM pg_policies
    WHERE schemaname IN (
        'identity','org','roles','assignments','processes',
        'standards','measures','governance','operations',
        'config','audit','notifications','events'
    );

    RAISE NOTICE '══════════════════════════════════════';
    RAISE NOTICE 'DWM DATABASE SETUP COMPLETE';
    RAISE NOTICE '══════════════════════════════════════';
    RAISE NOTICE 'Schemas created:  %', schema_count;
    RAISE NOTICE 'Tables created:   %', table_count;
    RAISE NOTICE 'Indexes created:  %', index_count;
    RAISE NOTICE 'Triggers created: %', trigger_count;
    RAISE NOTICE 'RLS policies:     %', policy_count;
    RAISE NOTICE '══════════════════════════════════════';

    IF schema_count < 13 THEN
        RAISE WARNING 'Expected 13 schemas, got %', schema_count;
    END IF;
    IF table_count < 45 THEN
        RAISE WARNING 'Expected 45+ tables, got %', table_count;
    END IF;
END $$;
