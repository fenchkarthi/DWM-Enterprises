import { apiClient, USE_MOCK } from './client';
import { mockDb } from '../mock/mockDb';

export const authService = {
    login: async (credentials: any, tenantId: string) => {
        if (USE_MOCK) {
            return {
                data: {
                    access_token: 'mock-jwt-token-123',
                    refresh_token: 'mock-refresh-token',
                    token_type: 'bearer'
                }
            };
        }
        return apiClient.post('/api/v1/core/auth/login', credentials, {
            headers: { 'X-Tenant-ID': tenantId }
        });
    },
    getMe: async () => {
        if (USE_MOCK) {
            return {
                data: {
                    user_account_id: 'per-1001',
                    username: 'ravi.kumar',
                    email: 'ravi.kumar@acmemfg.com',
                    role: 'L2',
                    status: 'ACTIVE'
                }
            };
        }
        return apiClient.get('/api/v1/core/auth/me');
    }
};
