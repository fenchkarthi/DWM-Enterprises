import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';
import { UIOrgUnit } from '@/types';
import { mockOrgUnits } from '@/services/mock/seed';

// Helper to convert flat list to tree for mock data
function buildTree(units: UIOrgUnit[], parentId: string | null = null): UIOrgUnit[] {
    return units
        .filter(u => u.parent_id === parentId)
        .map(u => ({ ...u, children: buildTree(units, u.org_unit_id) }));
}

export const organizationService = {
    getTree: async (): Promise<UIOrgUnit[]> => {
        if (env.VITE_USE_MOCK) {
            return buildTree(mockOrgUnits, null);
        }
        const res = await httpClient.get('/api/v1/core/organization/tree');
        return res as any;
    },
};
