import {
    UIOrgUnit,
    UIPosition,
    UIPerson,
    UIAssignment,
    UIProcess,
    UISOP
} from '@/types';

export const TENANT_ID = '00000000-0000-0000-0000-000000000001';

export const mockOrgUnits: UIOrgUnit[] = [
    { org_unit_id: 'org-ent', tenant_id: TENANT_ID, code: 'ACME', name: 'AcmeMfg Enterprise', type: 'Enterprise', parent_id: null, level: 1, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-reg-in', tenant_id: TENANT_ID, code: 'ACME-IN', name: 'India Region', type: 'Region', parent_id: 'org-ent', level: 2, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-site-chn', tenant_id: TENANT_ID, code: 'ACME-CHN', name: 'Chennai Site', type: 'Site', parent_id: 'org-reg-in', level: 3, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-site-mum', tenant_id: TENANT_ID, code: 'ACME-MUM', name: 'Mumbai Site', type: 'Site', parent_id: 'org-reg-in', level: 3, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-site-pun', tenant_id: TENANT_ID, code: 'ACME-PUN', name: 'Pune Site', type: 'Site', parent_id: 'org-reg-in', level: 3, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-dept-asm', tenant_id: TENANT_ID, code: 'DEP-ASM', name: 'Assembly Department', type: 'Department', parent_id: 'org-site-chn', level: 4, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-dept-qc', tenant_id: TENANT_ID, code: 'DEP-QC', name: 'Quality Control', type: 'Department', parent_id: 'org-site-chn', level: 4, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-dept-mnt', tenant_id: TENANT_ID, code: 'DEP-MNT', name: 'Maintenance', type: 'Department', parent_id: 'org-site-chn', level: 4, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-dept-log', tenant_id: TENANT_ID, code: 'DEP-LOG', name: 'Logistics', type: 'Department', parent_id: 'org-site-chn', level: 4, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-line-1', tenant_id: TENANT_ID, code: 'L1', name: 'Assembly Line 1', type: 'Team', parent_id: 'org-dept-asm', level: 5, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-line-2', tenant_id: TENANT_ID, code: 'L2', name: 'Assembly Line 2', type: 'Team', parent_id: 'org-dept-asm', level: 5, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { org_unit_id: 'org-line-3', tenant_id: TENANT_ID, code: 'L3', name: 'Assembly Line 3', type: 'Team', parent_id: 'org-dept-asm', level: 5, active_flag: true, version_no: 1, created_at: '', updated_at: '' },
];

export const mockPositions: UIPosition[] = [
    { position_id: 'pos-001', tenant_id: TENANT_ID, code: 'PS-001', title: 'Production Supervisor', org_unit_id: 'org-dept-asm', level: 'L2', active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { position_id: 'pos-002', tenant_id: TENANT_ID, code: 'PS-002', title: 'Quality Inspector', org_unit_id: 'org-dept-qc', level: 'L1', active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { position_id: 'pos-003', tenant_id: TENANT_ID, code: 'PS-003', title: 'Process Engineer', org_unit_id: 'org-site-chn', level: 'L3', active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { position_id: 'pos-004', tenant_id: TENANT_ID, code: 'PS-004', title: 'Shift Supervisor', org_unit_id: 'org-line-1', level: 'L2', active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { position_id: 'pos-005', tenant_id: TENANT_ID, code: 'PS-005', title: 'Maintenance Lead', org_unit_id: 'org-dept-mnt', level: 'L2', active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { position_id: 'pos-006', tenant_id: TENANT_ID, code: 'PS-006', title: 'Safety Officer', org_unit_id: 'org-site-chn', level: 'L2', active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { position_id: 'pos-007', tenant_id: TENANT_ID, code: 'PS-007', title: 'QC Manager', org_unit_id: 'org-dept-qc', level: 'L3', active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { position_id: 'pos-008', tenant_id: TENANT_ID, code: 'PS-008', title: 'Logistics Lead', org_unit_id: 'org-dept-log', level: 'L2', active_flag: false, version_no: 1, created_at: '', updated_at: '' },
    { position_id: 'pos-009', tenant_id: TENANT_ID, code: 'PS-009', title: 'Line Supervisor – Line 1', org_unit_id: 'org-line-1', level: 'L1', active_flag: true, version_no: 1, created_at: '', updated_at: '' },
    { position_id: 'pos-010', tenant_id: TENANT_ID, code: 'PS-010', title: 'Senior Process Engineer', org_unit_id: 'org-site-chn', level: 'L4', active_flag: true, version_no: 1, created_at: '', updated_at: '' },
];

export const mockPeople: UIPerson[] = [
    { id: 'per-1001', tenant_id: TENANT_ID, employee_id: 'EMP-1001', full_name: 'Ravi Kumar', email: 'ravi.kumar@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'RK', avatarColor: 'blue' },
    { id: 'per-1002', tenant_id: TENANT_ID, employee_id: 'EMP-1002', full_name: 'Priya Nair', email: 'priya.nair@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'PN', avatarColor: 'purple' },
    { id: 'per-1003', tenant_id: TENANT_ID, employee_id: 'EMP-1003', full_name: 'Anand Raj', email: 'anand.raj@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'AR', avatarColor: 'amber' },
    { id: 'per-1004', tenant_id: TENANT_ID, employee_id: 'EMP-1004', full_name: 'Deepa Krishnan', email: 'deepa.krishnan@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'DK', avatarColor: 'teal' },
    { id: 'per-1005', tenant_id: TENANT_ID, employee_id: 'EMP-1005', full_name: 'Suresh Babu', email: 'suresh.babu@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'SB', avatarColor: 'green' },
    { id: 'per-1006', tenant_id: TENANT_ID, employee_id: 'EMP-1006', full_name: 'Meena Sundaram', email: 'meena.sundaram@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'MS', avatarColor: 'rose' },
    { id: 'per-1007', tenant_id: TENANT_ID, employee_id: 'EMP-1007', full_name: 'Ramesh Pillai', email: 'ramesh.pillai@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'RP', avatarColor: 'indigo' },
    { id: 'per-1008', tenant_id: TENANT_ID, employee_id: 'EMP-1008', full_name: 'Kiran Varma', email: 'kiran.varma@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'KV', avatarColor: 'sky' },
    { id: 'per-1009', tenant_id: TENANT_ID, employee_id: 'EMP-1009', full_name: 'Arun Sekar', email: 'arun.sekar@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'AS', avatarColor: 'orange' },
    { id: 'per-1010', tenant_id: TENANT_ID, employee_id: 'EMP-1010', full_name: 'Lakshmi Iyer', email: 'lakshmi.iyer@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'LI', avatarColor: 'fuchsia' },
    { id: 'per-1011', tenant_id: TENANT_ID, employee_id: 'EMP-1011', full_name: 'Vikram Sharma', email: 'vikram.sharma@acmemfg.com', active_flag: true, version_no: 1, created_at: '', updated_at: '', initials: 'VS', avatarColor: 'cyan' },
    { id: 'per-1012', tenant_id: TENANT_ID, employee_id: 'EMP-1012', full_name: 'Nisha Menon', email: 'nisha.menon@acmemfg.com', active_flag: false, version_no: 1, created_at: '', updated_at: '', initials: 'NM', avatarColor: 'slate' },
];

export const mockAssignments: UIAssignment[] = [
    { id: 'asn-001', tenant_id: TENANT_ID, person_id: 'per-1001', position_id: 'pos-001', is_primary: true, effective_from: '2025-01-01', effective_to: null, active_flag: true, version_no: 1 },
    { id: 'asn-002', tenant_id: TENANT_ID, person_id: 'per-1001', position_id: 'pos-004', is_primary: false, effective_from: '2025-06-01', effective_to: '2026-06-30', active_flag: true, version_no: 1 },
    { id: 'asn-003', tenant_id: TENANT_ID, person_id: 'per-1002', position_id: 'pos-003', is_primary: true, effective_from: '2024-03-15', effective_to: null, active_flag: true, version_no: 1 },
    { id: 'asn-004', tenant_id: TENANT_ID, person_id: 'per-1003', position_id: 'pos-007', is_primary: true, effective_from: '2023-11-01', effective_to: null, active_flag: true, version_no: 1 },
];

export const mockProcesses: UIProcess[] = [
    { id: 'proc-001', tenant_id: TENANT_ID, code: 'P-ASM-001', name: 'Final Assembly Operation', owner_position_id: 'pos-001', status: 'EFFECTIVE', version_no: 1, created_at: '', updated_at: '' },
    { id: 'proc-002', tenant_id: TENANT_ID, code: 'P-ASM-002', name: 'Sub-Assembly Preparation', owner_position_id: 'pos-001', status: 'EFFECTIVE', version_no: 1, created_at: '', updated_at: '' },
    { id: 'proc-003', tenant_id: TENANT_ID, code: 'P-QC-001', name: 'In-Process Quality Inspection', owner_position_id: 'pos-007', status: 'EFFECTIVE', version_no: 1, created_at: '', updated_at: '' },
    { id: 'proc-004', tenant_id: TENANT_ID, code: 'P-QC-002', name: 'Final Quality Acceptance', owner_position_id: 'pos-007', status: 'DRAFT', version_no: 1, created_at: '', updated_at: '' },
    { id: 'proc-005', tenant_id: TENANT_ID, code: 'P-MNT-001', name: 'Preventive Maintenance Cycle', owner_position_id: 'pos-005', status: 'APPROVED', version_no: 1, created_at: '', updated_at: '' },
    { id: 'proc-006', tenant_id: TENANT_ID, code: 'P-LOG-001', name: 'Incoming Goods Receiving', owner_position_id: 'pos-008', status: 'EFFECTIVE', version_no: 1, created_at: '', updated_at: '' },
];

export const mockSOPs: UISOP[] = [
    { id: 'sop-001', tenant_id: TENANT_ID, code: 'SOP-QC-001', title: 'Kit Verification SOP', process_id: 'proc-001', owner_position_id: 'pos-002', language: 'en', criticality: 'HIGH', status: 'EFFECTIVE', effective_from: '2025-01-01', effective_to: null, version_no: 1, steps: [], created_at: '', updated_at: '' },
    { id: 'sop-002', tenant_id: TENANT_ID, code: 'SOP-ASM-001', title: 'Torque Fastener Application', process_id: 'proc-001', owner_position_id: 'pos-001', language: 'en', criticality: 'CRITICAL', status: 'SUBMITTED', effective_from: null, effective_to: null, version_no: 2, steps: [], created_at: '', updated_at: '' },
    { id: 'sop-003', tenant_id: TENANT_ID, code: 'SOP-ASM-002', title: 'Assembly Line Setup SOP', process_id: 'proc-001', owner_position_id: 'pos-001', language: 'en', criticality: 'MEDIUM', status: 'SUBMITTED', effective_from: null, effective_to: null, version_no: 2, steps: [], created_at: '', updated_at: '' },
];
