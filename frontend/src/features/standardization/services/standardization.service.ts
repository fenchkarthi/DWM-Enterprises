import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';
import { UISOP } from '@/types';
import { mockSOPs } from '@/services/mock/seed';

export const standardizationService = {
    listSOPs: async (): Promise<UISOP[]> => {
        if (env.VITE_USE_MOCK) return mockSOPs;
        const res = await httpClient.get('/api/v1/standards/sops/');
        return res as any;
    },
};
