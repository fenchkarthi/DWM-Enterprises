import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';
import { UIAssignment } from '@/types';
import { mockAssignments } from '@/services/mock/seed';

export const assignmentService = {
    list: async (): Promise<UIAssignment[]> => {
        if (env.VITE_USE_MOCK) return mockAssignments;
        const res = await httpClient.get('/api/v1/core/assignments/');
        return res as any;
    },
};
