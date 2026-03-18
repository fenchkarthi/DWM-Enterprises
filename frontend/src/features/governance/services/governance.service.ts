import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';
import { UIApprovalRequest, UINotification, UIAuditEvent } from '@/types';

export const governanceService = {
    getApprovals: async (): Promise<UIApprovalRequest[]> => {
        if (env.VITE_USE_MOCK) return [] as UIApprovalRequest[];
        const res = await httpClient.get('/api/v1/governance/approvals/');
        return res as any; // Unwrapped by httpClient interceptor
    },
    makeDecision: async (requestId: string, payload: { decision: 'APPROVED' | 'REJECTED' | 'REQUESTS_CHANGES', comments?: string }) => {
        if (env.VITE_USE_MOCK) return { id: requestId, status: payload.decision };
        return httpClient.post(`/api/v1/governance/approvals/${requestId}/decision`, payload);
    },
    getNotifications: async (unreadOnly = false): Promise<UINotification[]> => {
        if (env.VITE_USE_MOCK) return [] as UINotification[];
        const res = await httpClient.get('/api/v1/governance/notifications/', { params: { unread_only: unreadOnly } });
        return res as any;
    },
    markNotificationRead: async (id: string) => {
        if (env.VITE_USE_MOCK) return true;
        return httpClient.put(`/api/v1/governance/notifications/${id}/read`);
    },
    queryAuditEvents: async (query: any): Promise<UIAuditEvent[]> => {
        if (env.VITE_USE_MOCK) return [] as UIAuditEvent[];
        const res = await httpClient.post('/api/v1/governance/audit/query', query);
        return res as any;
    }
};
