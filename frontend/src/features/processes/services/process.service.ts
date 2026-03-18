import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';
import { UIProcess } from '@/types';
import { mockProcesses } from '@/services/mock/seed';

export const processService = {
    list: async (): Promise<UIProcess[]> => {
        if (env.VITE_USE_MOCK) return mockProcesses;
        const res = await httpClient.get('/api/v1/standards/processes/');
        return res as any;
    },
};
