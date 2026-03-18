import { useQuery } from '@tanstack/react-query';
import { auditService } from '../services/audit.service';

export const auditKeys = {
    query: (queryPayload: any) => ['audit', 'query', queryPayload] as const,
};

export const useAuditHistory = (queryPayload: any = {}) => {
    return useQuery({
        queryKey: auditKeys.query(queryPayload),
        queryFn: () => auditService.query(queryPayload),
    });
};
