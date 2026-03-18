import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';

export interface AuditLog {
    event_id: string;
    action: string;
    entity_type: string;
    entity_id: string;
    actorName: string;
    created_at: string;
}

const mockLogs: AuditLog[] = [
    { event_id: 'ev-001', action: 'CREATED', entity_type: 'SOP', entity_id: 'SOP-001', actorName: 'Ravi Kumar', created_at: '2023-10-10T14:00:00Z' },
    { event_id: 'ev-002', action: 'MODIFIED', entity_type: 'Position', entity_id: 'POS-02', actorName: 'Admin System', created_at: '2023-10-09T09:12:00Z' },
    { event_id: 'ev-003', action: 'APPROVED', entity_type: 'Approval', entity_id: 'Req-001', actorName: 'Priya Nair', created_at: '2023-10-08T16:45:00Z' },
];

export const auditService = {
    query: async (queryPayload: any): Promise<AuditLog[]> => {
        if (env.VITE_USE_MOCK) return mockLogs;
        const res = await httpClient.post('/api/v1/governance/audit/query', queryPayload);
        return res as any;
    },
};
