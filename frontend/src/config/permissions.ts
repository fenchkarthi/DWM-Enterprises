export const PERMISSIONS = {
    // Core
    ORG_READ: 'organization:read',
    ORG_WRITE: 'organization:write',
    POSITIONS_READ: 'positions:read',
    PEOPLE_READ: 'people:read',
    ASSIGNMENTS_READ: 'assignments:read',

    // Standards
    PROCESSES_READ: 'processes:read',
    PROCESSES_CREATE: 'processes:create',
    SOPS_READ: 'sops:read',
    SOPS_CREATE: 'sops:create',
    SOPS_APPROVE: 'sops:approve',
    MEASURES_READ: 'measures:read',

    // Governance
    GOVERNANCE_APPROVE: 'governance:approve',
    AUDIT_READ: 'audit:read',
} as const;
