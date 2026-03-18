import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';
import { UIRoleSheet } from '@/types';

const mockRoleSheetDetail: UIRoleSheet = {
    id: 'RS-POS-001',
    role_sheet_id: 'RS-POS-001',
    tenant_id: 'TEN-001',
    level: 'Position Level',
    parent_role_sheet_id: null,
    position_id: 'pos-01',
    positionName: 'Production Supervisor',
    org_unit_id: 'org-01',
    orgUnitName: 'Assembly',
    purpose: 'The Production Supervisor is responsible for the day-to-day execution of manufacturing operations on the assembly line. This role ensures that production targets, quality standards, safety requirements, and governance obligations are met consistently across all assigned shifts and lines within the Chennai site.',
    authority_matrix_json: {},
    competency_requirements_json: [],
    status: 'Submitted',
    version_no: 3,
    effective_from: '2024-01-01',
    effective_to: null,
    authority_matrix: [
        { id: 'auth-1', authority: 'Approve Production SOPs', granted: true, level: 'Site', constraint: 'Chennai site only' },
        { id: 'auth-2', authority: 'Sign-off Quality Deviations', granted: true, level: 'Dept', constraint: 'Assembly Dept' },
        { id: 'auth-3', authority: 'Approve Budget > 50K', granted: false, level: '---', constraint: 'Escalate to Site Head' },
        { id: 'auth-4', authority: 'Delegate Signing Authority', granted: true, level: 'Team', constraint: 'Max 30 days' },
        { id: 'auth-5', authority: 'Approve Process Change Requests', granted: true, level: 'Site', constraint: 'Critical changes need QC Manager co-sign' }
    ],
    competencies: [
        { id: 'c-1', category: 'Technical', name: 'Assembly Process Knowledge', requiredLevel: 'Expert', currentLevel: 'Expert', status: 'Met', source: 'Position Level', notes: 'Covers sub-assembly & final assembly ops' },
        { id: 'c-2', category: 'Technical', name: 'Torque Tool Operation & Calibration', requiredLevel: 'Expert', currentLevel: 'Practitioner', status: 'Gap', source: 'Position Level', notes: 'Calibration SOP training pending' },
        { id: 'c-3', category: 'Technical', name: 'Quality Inspection Methods', requiredLevel: 'Practitioner', currentLevel: 'Practitioner', status: 'Met', source: 'Inherited - Dept', notes: 'Per ISO 9001 inspection checklists' },
        { id: 'c-4', category: 'Technical', name: 'ERP / Production Planning System', requiredLevel: 'Practitioner', currentLevel: 'Awareness', status: 'Gap', source: 'Inherited - Site', notes: 'SAP PM module - training scheduled Q2' },
        { id: 'c-5', category: 'Technical', name: 'PFC & SOP Authoring', requiredLevel: 'Expert', currentLevel: 'Expert', status: 'Met', source: 'Position Level', notes: '—' },
        { id: 'c-6', category: 'Leadership', name: 'Conflict Resolution', requiredLevel: 'Practitioner', currentLevel: 'Awareness', status: 'Gap', source: 'Position Level', notes: 'Leadership training Recommended' },
        { id: 'c-7', category: 'Leadership', name: 'Shift Manning & Allocation', requiredLevel: 'Expert', currentLevel: 'Practitioner', status: 'Gap', source: 'Position Level', notes: 'On-job training in progress' },
        { id: 'c-8', category: 'Leadership', name: 'Performance Coaching', requiredLevel: 'Practitioner', currentLevel: 'Practitioner', status: 'Met', source: 'Position Level', notes: '—' },
        { id: 'c-9', category: 'Governance', name: 'EHS Standards Compliance', requiredLevel: 'Practitioner', currentLevel: 'Awareness', status: 'Gap', source: 'Inherited - Site', notes: 'Annual safety refresher pending' },
        { id: 'c-10', category: 'Governance', name: 'Internal Audit Protocols', requiredLevel: 'Awareness', currentLevel: 'Awareness', status: 'Met', source: 'Position Level', notes: '—' }
    ],
    inheritance: {
        levels: [
            { id: 'lvl-1', source: 'Enterprise Role Sheet', itemCount: 12, type: 'base' },
            { id: 'lvl-2', source: 'Chennai Site Role Sheet', itemCount: 18, type: 'inherited' },
            { id: 'lvl-3', source: 'Assembly Department Role Sheet', itemCount: 22, type: 'inherited' }
        ],
        overrides: [
            { id: 'ov-1', description: 'Drive process improvement initiatives', inheritedValue: 'Enterprise Level', overrideValue: 'Site only' },
            { id: 'ov-2', description: 'Ensure first-pass yield ≥ 98% on all lines', inheritedValue: 'Inherited', overrideValue: '> 97.5%' }
        ]
    },
    responsibilities: [
        { id: '1', role_sheet_id: 'RS-POS-001', responsibility_type: 'Process Ownership', description: 'Own and maintain Final Assembly Process', display_order: 1 },
        { id: '2', role_sheet_id: 'RS-POS-001', responsibility_type: 'Process Ownership', description: 'Drive process improvement initiatives', display_order: 2 },
        { id: '3', role_sheet_id: 'RS-POS-001', responsibility_type: 'Quality', description: 'Monitor defect rates and implement corrective actions', display_order: 3 },
        { id: '4', role_sheet_id: 'RS-POS-001', responsibility_type: 'People', description: 'Manage shift schedules and performance reviews', display_order: 4 },
        { id: '5', role_sheet_id: 'RS-POS-001', responsibility_type: 'Governance', description: 'Ensure compliance with safety protocols', display_order: 5 }
    ],
    process_refs: [
        {
            id: 'pr-1', role_sheet_id: 'RS-POS-001', process_id: 'p-1', relationship_type: 'Owner',
            processCode: 'P-ASM-001', processName: 'Final Assembly Operation', category: 'Manufacturing',
            criticality: 'Critical', roleName: 'Owner', roleDescription: 'Process Owner',
            linkSource: 'Position Assignment', linkSourceType: 'Position Assignment',
            pfcsCount: 2, sopsCount: 5, measuresCount: 8, status: 'Effective'
        },
        {
            id: 'pr-2', role_sheet_id: 'RS-POS-001', process_id: 'p-3', relationship_type: 'Owner',
            processCode: 'P-ASM-003', processName: 'Engine Assembly Subassembly', category: 'Manufacturing',
            criticality: 'Critical', roleName: 'Owner', roleDescription: 'Process Owner',
            linkSource: 'Position Assignment', linkSourceType: 'Position Assignment',
            pfcsCount: 2, sopsCount: 6, measuresCount: 9, status: 'Effective'
        },
        {
            id: 'pr-3', role_sheet_id: 'RS-POS-001', process_id: 'p-qc-1', relationship_type: 'Approver',
            processCode: 'P-QC-001', processName: 'In-Process Quality Inspection', category: 'Quality',
            criticality: 'Critical', roleName: 'Approver', roleDescription: 'SOP Approver',
            linkSource: 'Inherited - Dept Level', linkSourceType: 'Inherited',
            pfcsCount: 1, sopsCount: 4, measuresCount: 10, status: 'Effective'
        },
        {
            id: 'pr-4', role_sheet_id: 'RS-POS-001', process_id: 'p-2', relationship_type: 'Reviewer',
            processCode: 'P-ASM-002', processName: 'Sub-Assembly Preparation', category: 'Manufacturing',
            criticality: 'High', roleName: 'Reviewer', roleDescription: 'Process Reviewer',
            linkSource: 'Inherited - Dept Level', linkSourceType: 'Inherited',
            pfcsCount: 1, sopsCount: 3, measuresCount: 5, status: 'Effective'
        },
        {
            id: 'pr-5', role_sheet_id: 'RS-POS-001', process_id: 'p-mnt-1', relationship_type: 'Approver',
            processCode: 'P-MNT-001', processName: 'Preventive Maintenance Cycle', category: 'Maintenance',
            criticality: 'High', roleName: 'Approver', roleDescription: 'SOP Approver',
            linkSource: 'Site Level', linkSourceType: 'Site Level',
            pfcsCount: 1, sopsCount: 3, measuresCount: 6, status: 'Approved'
        }
    ],
    measure_refs: [
        {
            id: 'mr-1', role_sheet_id: 'RS-POS-001', measure_id: 'm-1',
            measureCode: 'KPI-002', measureName: 'Overall Equipment Effectiveness',
            measureType: 'KPI', roleInMeasure: 'Owner', uom: '%', target: '≥ 85%',
            frequency: 'Daily', criticality: 'Critical', linkedVia: 'Position - Owner', status: 'Effective'
        },
        {
            id: 'mr-2', role_sheet_id: 'RS-POS-001', measure_id: 'm-2',
            measureCode: 'MP-001', measureName: 'Cycle Time - Assembly',
            measureType: 'MP', roleInMeasure: 'Owner', uom: 'min', target: '≤ 12.5',
            frequency: 'Real-time', criticality: 'High', linkedVia: 'Position - Owner', status: 'Effective'
        },
        {
            id: 'mr-3', role_sheet_id: 'RS-POS-001', measure_id: 'm-3',
            measureCode: 'KPI-001', measureName: 'First Pass Yield',
            measureType: 'KPI', roleInMeasure: 'Accountable', uom: '%', target: '≥ 98%',
            frequency: 'Daily', criticality: 'Critical', linkedVia: 'Process Owner - P-ASM-001', status: 'Effective'
        },
        {
            id: 'mr-4', role_sheet_id: 'RS-POS-001', measure_id: 'm-4',
            measureCode: 'MP-002', measureName: 'Torque Compliance Rate',
            measureType: 'MP', roleInMeasure: 'Accountable', uom: '%', target: '= 100%',
            frequency: 'Daily', criticality: 'Critical', linkedVia: 'SOP Owner - SOP-ASM-001', status: 'Effective'
        },
        {
            id: 'mr-5', role_sheet_id: 'RS-POS-001', measure_id: 'm-5',
            measureCode: 'CP-001', measureName: 'Fastener Torque Value',
            measureType: 'CP', roleInMeasure: 'Accountable', uom: 'Nm', target: '25 ±2',
            frequency: 'Real-time', criticality: 'Critical', linkedVia: 'SOP Owner - SOP-ASM-001', status: 'Effective'
        },
        {
            id: 'mr-6', role_sheet_id: 'RS-POS-001', measure_id: 'm-6',
            measureCode: 'KPI-003', measureName: 'Scrap Rate',
            measureType: 'KPI', roleInMeasure: 'Accountable', uom: '%', target: '< 0.5%',
            frequency: 'Daily', criticality: 'High', linkedVia: 'Process Owner - P-ASM-003', status: 'Draft'
        },
        {
            id: 'mr-7', role_sheet_id: 'RS-POS-001', measure_id: 'm-7',
            measureCode: 'KPI-004', measureName: 'Labor Productivity',
            measureType: 'KPI', roleInMeasure: 'Owner', uom: 'units/hr', target: '> 12',
            frequency: 'Shift-wise', criticality: 'Medium', linkedVia: 'Position - Owner', status: 'Effective'
        },
        {
            id: 'mr-8', role_sheet_id: 'RS-POS-001', measure_id: 'm-8',
            measureCode: 'MP-003', measureName: 'Machine Availability',
            measureType: 'MP', roleInMeasure: 'Accountable', uom: '%', target: '> 95%',
            frequency: 'Daily', criticality: 'High', linkedVia: 'Inherited - Dept Level', status: 'Effective'
        }
    ]
} as any;

export const roleSheetService = {
    list: async (): Promise<UIRoleSheet[]> => {
        if (env.VITE_USE_MOCK) return [mockRoleSheetDetail] as any;
        const res = await httpClient.get('/api/v1/roles/role-sheets/');
        return res as any;
    },
    getById: async (id: string): Promise<UIRoleSheet> => {
        if (env.VITE_USE_MOCK) return mockRoleSheetDetail;
        const res = await httpClient.get(`/api/v1/roles/role-sheets/${id}`);
        return res as any;
    },
};
