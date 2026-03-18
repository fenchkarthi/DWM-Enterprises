import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';
import { UIPerson } from '@/types';
import { mockPeople } from '@/services/mock/seed';

export const personService = {
    list: async (orgUnitId?: string): Promise<UIPerson[]> => {
        if (env.VITE_USE_MOCK) {
            let data = mockPeople;
            if (orgUnitId) data = data.filter(p => p.homeOrgUnitName === orgUnitId); // Naive mock filter implementation
            return data;
        }
        const res = await httpClient.get('/api/v1/core/people/', { params: { org_unit_id: orgUnitId } });
        return res as any;
    },
};
