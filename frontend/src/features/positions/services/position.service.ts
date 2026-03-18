import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';
import { UIPosition } from '@/types';
import { mockPositions } from '@/services/mock/seed';

export const positionService = {
    list: async (orgUnitId?: string): Promise<UIPosition[]> => {
        if (env.VITE_USE_MOCK) {
            let data = mockPositions;
            if (orgUnitId) data = data.filter(p => p.org_unit_id === orgUnitId);
            return data;
        }
        const res = await httpClient.get('/api/v1/core/positions/', { params: { org_unit_id: orgUnitId } });
        return res as any;
    },
};
