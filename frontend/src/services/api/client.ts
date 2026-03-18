import axios, { AxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth.store';
import { useUIStore } from '@/stores/ui.store';
import { notification } from 'antd';

export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false'; // default is true

export const apiClient = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
    timeout: 10000,
    headers: {
        'Content-Type': 'application/json',
    },
});

apiClient.interceptors.request.use((config) => {
    const { token, tenantId } = useAuthStore.getState();
    if (token) config.headers.Authorization = `Bearer ${token}`;
    if (tenantId) config.headers['X-Tenant-ID'] = tenantId;
    return config;
});

apiClient.interceptors.response.use(
    (response) => {
        // Return the nested "data" object per the ApiResponse signature
        if (response.data && 'success' in response.data) {
            return response.data; // This returns the ApiResponse object
        }
        return response;
    },
    (error: AxiosError<any>) => {
        if (error.response?.status === 401) {
            useAuthStore.getState().logout();
            window.location.href = '/login';
            notification.error({ message: 'Session Expired', description: 'Please login again.' });
        } else {
            console.error('API Error:', error);
            notification.error({ message: 'Error', description: error.response?.data?.error || 'An unexpected error occurred.' });
        }
        return Promise.reject(error);
    }
);
