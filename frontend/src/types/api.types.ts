// ╔══════════════════════════════════════════════════════════════════════╗
// ║   DWM PLATFORM — API TYPE DEFINITIONS                               ║
// ║   These types mirror the backend Pydantic schemas                   ║
// ║   Source of truth: .antigravity/context/DATA_CONTRACTS.md           ║
// ╚══════════════════════════════════════════════════════════════════════╝

// ── COMMON ────────────────────────────────────────────────────────────

export interface ApiResponse<T> {
    success: boolean;
    data?: T;
    error?: string;
    error_code?: string;
    pagination?: Pagination;
}

export interface Pagination {
    page: number;
    page_size: number;
    total: number;
    total_pages: number;
}

export interface PaginatedRequest {
    page?: number;
    page_size?: number;
    search?: string;
    sort_by?: string;
    sort_dir?: 'asc' | 'desc';
}

// ── ENUMS ────────────────────────────────────────────────────────────

export type StandardLifecycleStatus = 'DRAFT' | 'SUBMITTED' | 'APPROVED' | 'EFFECTIVE' | 'SUPERSEDED';
export type UserLevel = 'L0' | 'L1' | 'L2' | 'L3' | 'L4';
export type RAGStatus = 'RED' | 'AMBER' | 'GREEN';
export type Criticality = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
export type Severity = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';

export type AbnormalityStatus =
    | 'OPEN'
    | 'OPEN_RCA'
    | 'RCA_SUBMITTED'
    | 'SOP_LINKED'
    | 'CLOSED';

export type ApprovalStatus = 'PENDING' | 'APPROVED' | 'REJECTED' | 'WITHDRAWN';
export type PDCAStage = 'PLAN' | 'DO' | 'CHECK' | 'ACT';

// ── CORE SERVICE ──────────────────────────────────────────────────────

export interface OrgUnitResponse {
    id: string;
    tenant_id: string;
    code: string;
    name: string;
    parent_id: string | null;
    level: number;
    active_flag: boolean;
    version_no: number;
    created_at: string;
    updated_at: string;
}

export interface PositionResponse {
    id: string;
    tenant_id: string;
    code: string;
    title: string;
    org_unit_id: string;
    level: UserLevel;
    active_flag: boolean;
    version_no: number;
    created_at: string;
    updated_at: string;
}

export interface PersonResponse {
    id: string;
    tenant_id: string;
    employee_id: string;
    full_name: string;
    email: string;
    active_flag: boolean;
    version_no: number;
    created_at: string;
    updated_at: string;
}

export interface AssignmentResponse {
    id: string;
    tenant_id: string;
    person_id: string;
    position_id: string;
    is_primary: boolean;
    effective_from: string;
    effective_to: string | null;
    active_flag: boolean;
    version_no: number;
}

export interface AuthTokenResponse {
    access_token: string;
    refresh_token: string;
    token_type: 'bearer';
    expires_in: number;
}

export interface CurrentUserResponse {
    user_id: string;
    tenant_id: string;
    person_id: string;
    position_id: string | null;
    email: string;
    full_name: string;
    role: UserLevel;
    permissions: string[];
}

// ── STANDARDS SERVICE ─────────────────────────────────────────────────

export interface ProcessResponse {
    id: string;
    tenant_id: string;
    code: string;
    name: string;
    owner_position_id: string;
    status: StandardLifecycleStatus;
    version_no: number;
    created_at: string;
    updated_at: string;
}

export interface SOPStepResponse {
    id: string;
    sop_id: string;
    step_number: number;
    title: string;
    description: string;
    responsible_position_id: string | null;
    linked_pfc_node_id: string | null;
    evidence_requirement: string | null;
    critical_flag: boolean;
    safety_note: string | null;
    quality_note: string | null;
    timing_rule: string | null;
    conditional_expression: string | null;
    version_no: number;
}

export interface SOPResponse {
    id: string;
    tenant_id: string;
    code: string;
    title: string;
    process_id: string;
    owner_position_id: string;
    language: string;
    criticality: Criticality;
    status: StandardLifecycleStatus;
    effective_from: string | null;
    effective_to: string | null;
    version_no: number;
    steps: SOPStepResponse[];
    created_at: string;
    updated_at: string;
}

export interface MeasureResponse {
    id: string;
    tenant_id: string;
    code: string;
    name: string;
    process_id: string;
    owner_position_id: string;
    unit: string;
    frequency: 'DAILY' | 'WEEKLY' | 'MONTHLY';
    target_value: number;
    red_threshold: number;
    amber_threshold: number;
    status: StandardLifecycleStatus;
    version_no: number;
}

// ── OPERATIONS SERVICE ────────────────────────────────────────────────

export interface KPIEntryResponse {
    id: string;
    tenant_id: string;
    measure_id: string;
    period_date: string;
    actual_value: number;
    target_value: number;
    rag_status: RAGStatus;
    entered_by_person_id: string;
    version_no: number;
    created_at: string;
}

export interface RCAResponse {
    id: string;
    abnormality_id: string;
    root_cause: string;
    contributing_factors: string | null;
    submitted_by_person_id: string;
    submitted_at: string;
}

export interface CorrectiveActionResponse {
    id: string;
    abnormality_id: string;
    pdca_stage: PDCAStage;
    description: string;
    owner_position_id: string;
    due_date: string | null;
    status: 'PENDING' | 'COMPLETE';
    completed_at: string | null;
    version_no: number;
}

export interface AbnormalityResponse {
    id: string;
    tenant_id: string;
    reference_number: string;
    title: string;
    description: string;
    raised_by_person_id: string;
    org_unit_id: string;
    process_id: string | null;
    severity: Severity;
    status: AbnormalityStatus;
    rca: RCAResponse | null;
    corrective_actions: CorrectiveActionResponse[];
    version_no: number;
    created_at: string;
    updated_at: string;
}

// ── GOVERNANCE SERVICE ────────────────────────────────────────────────

export interface ApprovalRequestResponse {
    id: string;
    tenant_id: string;
    object_type: 'SOP' | 'PROCESS' | 'MEASURE';
    object_id: string;
    status: ApprovalStatus;
    requested_by_person_id: string;
    approver_position_id: string;
    decision_at: string | null;
    comments: string | null;
    version_no: number;
    created_at: string;
}

export interface AuditEventResponse {
    id: string;
    tenant_id: string;
    event_type: string;
    aggregate_type: string;
    aggregate_id: string;
    actor_person_id: string;
    old_state: Record<string, unknown> | null;
    new_state: Record<string, unknown> | null;
    occurred_at: string;
}

export interface NotificationResponse {
    id: string;
    tenant_id: string;
    recipient_person_id: string;
    type: string;
    title: string;
    body: string;
    reference_type: string | null;
    reference_id: string | null;
    read_at: string | null;
    created_at: string;
}
export interface RoleSheetResponse {
    id: string;
    tenant_id: string;
    level: string; // RoleSheetLevel
    parent_role_sheet_id: string | null;
    position_id: string | null;
    org_unit_id: string | null;
    purpose: string | null;
    authority_matrix_json: Record<string, unknown>;
    competency_requirements_json: Array<unknown>;
    status: string; // Status
    effective_from: string | null;
    effective_to: string | null;
    version_no: number;
    responsibilities?: RoleSheetResponsibilityResponse[];
    process_refs?: RoleSheetProcessRefResponse[];
    measure_refs?: RoleSheetMeasureRefResponse[];
}

export interface RoleSheetResponsibilityResponse {
    id: string;
    role_sheet_id: string;
    responsibility_type: string; // ResponsibilityType
    description: string;
    display_order: number;
}

export interface RoleSheetProcessRefResponse {
    id: string;
    role_sheet_id: string;
    process_id: string;
    relationship_type: string; // relationship_type
}

export interface RoleSheetMeasureRefResponse {
    id: string;
    role_sheet_id: string;
    measure_id: string;
    reference_scope: string | null;
}
