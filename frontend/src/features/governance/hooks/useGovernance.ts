import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { governanceService } from '../services/governance.service';
import { notification } from 'antd';

// Keys
export const governanceKeys = {
    allApprovals: ['approvals'] as const,
    allNotifications: ['notifications'] as const,
    allAudit: ['audit'] as const,
};

// Hooks
export const useApprovals = () => {
    return useQuery({
        queryKey: governanceKeys.allApprovals,
        queryFn: () => governanceService.getApprovals(),
    });
};

export const useApprovalDecision = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: ({ id, decision, comments }: { id: string, decision: 'APPROVED' | 'REJECTED' | 'REQUESTS_CHANGES', comments?: string }) =>
            governanceService.makeDecision(id, { decision, comments }),
        onSuccess: () => {
            notification.success({ message: 'Success', description: 'Approval decision recorded successfully.' });
            queryClient.invalidateQueries({ queryKey: governanceKeys.allApprovals });
        },
        onError: (err: any) => {
            notification.error({ message: 'Error', description: err.message || 'Failed to record decision.' });
        }
    });
};

export const useNotifications = (unreadOnly = false) => {
    return useQuery({
        queryKey: [...governanceKeys.allNotifications, unreadOnly],
        queryFn: () => governanceService.getNotifications(unreadOnly),
    });
};

export const useAuditQuery = (query: any) => {
    return useQuery({
        queryKey: [...governanceKeys.allAudit, query],
        queryFn: () => governanceService.queryAuditEvents(query),
    });
};
