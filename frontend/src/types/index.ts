export * from './api.types';
import {
    OrgUnitResponse,
    PositionResponse,
    PersonResponse,
    AssignmentResponse,
    ProcessResponse,
    SOPResponse,
    MeasureResponse,
    ApprovalRequestResponse,
    AuditEventResponse,
    NotificationResponse,
    Criticality,
    RoleSheetResponse,
    RoleSheetResponsibilityResponse,
    RoleSheetProcessRefResponse,
    RoleSheetMeasureRefResponse
} from './api.types';

// UI-Specific Augmented Types (adding computed fields needed by the UI)

export interface UIOrgUnit extends Omit<OrgUnitResponse, 'id'> {
    org_unit_id: string;
    id?: string;
    type?: string;
    children?: UIOrgUnit[];
}

export interface UIPosition extends Omit<PositionResponse, 'id'> {
    position_id: string;
    id?: string;
    orgUnitName?: string;
    reportsToName?: string;
    activeAssignmentCount?: number;
    resolvedOwnerName?: string;
    can_own_process?: boolean;
    can_approve?: boolean;
    can_audit?: boolean;
}

export interface UIPerson extends PersonResponse {
    employee_code?: string;
    employment_type?: string;
    status?: string;
    homeOrgUnitName?: string;
    activeAssignmentCount?: number;
    initials: string;
    avatarColor: string;
}

export interface UIAssignment extends AssignmentResponse {
    personName?: string;
    positionName?: string;
    contextString?: string;
}

export interface UIProcess extends ProcessResponse {
    ownerPositionName?: string;
    ownerName?: string;
    description?: string;
    resolvedOwnerName?: string;
    category?: string; // e.g. "Manufacturing", "Quality"
    criticality?: Criticality;
    sopsCount?: number;
    isOwnershipResolved?: boolean;
}

export interface UISOP extends SOPResponse {
    processName?: string;
    ownerPositionName?: string;
}

export interface UIMeasure extends MeasureResponse {
    ownerPositionName?: string;
    resolvedOwnerName?: string;
    resolutionStatus?: 'Resolved' | 'Ownership Gap' | 'Invalid Context';
    linksCount?: number;
}

export interface UIApprovalRequest extends ApprovalRequestResponse {
    objectTitle?: string;
    requesterName?: string;
    stepName?: string;
    dueDate?: string;
}

export interface UIAuditEvent extends AuditEventResponse {
    actorName?: string;
    objectTitle?: string;
}

export interface UINotification extends NotificationResponse {
    isRead?: boolean;
}

// Global Context State (used for the Context Bar)
export interface GlobalContextState {
    siteId: string | null;
    siteName: string | null;
    deptId: string | null;
    deptName: string | null;
    lineId: string | null;
    lineName: string | null;
    shift: string | null;
}
export interface UIAuthorityItem {
    id: string;
    authority: string;
    granted: boolean;
    level: string;
    constraint: string;
}

export interface UICompetencyItem {
    id: string;
    category: string;
    name: string;
    requiredLevel: 'Awareness' | 'Practitioner' | 'Expert';
    currentLevel: 'Awareness' | 'Practitioner' | 'Expert' | null;
    status: 'Met' | 'Gap';
    source: string;
    notes: string;
}

export interface UIInheritanceLevel {
    id: string;
    source: string;
    itemCount: number;
    type: 'base' | 'inherited';
}

export interface UIOverrideItem {
    id: string;
    description: string;
    inheritedValue: string;
    overrideValue: string;
}

export interface UIRoleSheet extends RoleSheetResponse {
    authority_matrix?: UIAuthorityItem[];
    competencies?: UICompetencyItem[];
    inheritance?: {
        levels: UIInheritanceLevel[];
        overrides: UIOverrideItem[];
    };
    positionName?: string;
    orgUnitName?: string;
    parentRoleSheetName?: string;
}

export interface UIRoleSheetResponsibility extends RoleSheetResponsibilityResponse { }
export interface UIRoleSheetProcessRef extends RoleSheetProcessRefResponse {
    processCode?: string;
    processName?: string;
    category?: string;
    criticality?: 'Critical' | 'High' | 'Medium' | 'Low';
    roleName?: string;
    roleDescription?: string;
    linkSource?: string;
    linkSourceType?: 'Position Assignment' | 'Inherited' | 'Site Level';
    pfcsCount?: number;
    sopsCount?: number;
    measuresCount?: number;
    status?: string;
}
export interface UIRoleSheetMeasureRef extends RoleSheetMeasureRefResponse {
    measureCode?: string;
    measureName?: string;
    measureType?: 'KPI' | 'MP' | 'CP' | 'Accountable';
    roleInMeasure?: 'Owner' | 'Accountable';
    uom?: string;
    target?: string;
    frequency?: string;
    criticality?: 'Critical' | 'High' | 'Medium' | 'Low';
    linkedVia?: string;
    status?: string;
}
