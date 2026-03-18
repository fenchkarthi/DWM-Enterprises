import { httpClient } from '@/lib/httpClient';
import { env } from '@/config/env';
import { UIMeasure } from '@/types';

// Simple mock for now
const mockMeasures: any[] = [
    { id: '1', code: 'MS-001', name: 'First Pass Yield', unit: '%', target_value: 98 },
    { id: '2', code: 'MS-002', name: 'Cycle Time', unit: 'mins', target_value: 15 },
];

export const measureService = {
    list: async (): Promise<UIMeasure[]> => {
        if (env.VITE_USE_MOCK) return mockMeasures;
        const res = await httpClient.get('/api/v1/standards/measures/');
        return res as any;
    },
};
