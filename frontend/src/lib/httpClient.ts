import axios, { AxiosError } from 'axios';
import { env } from '@/config/env';
import { useAuthStore } from '@/stores/auth.store';

export const httpClient = axios.create({
    baseURL: env.VITE_API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

httpClient.interceptors.request.use((config) => {
    const { token, tenantId } = useAuthStore.getState();
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    if (tenantId) {
        config.headers['X-Tenant-ID'] = tenantId;
    }
    return config;
});

// AppError to normalize API errors
export class AppError extends Error {
    constructor(public message: string, public code?: string, public status?: number) {
        super(message);
        this.name = 'AppError';
    }
}

httpClient.interceptors.response.use(
    (response) => {
        // Unwrap standard DWM envelope { data: T, meta: ... }
        return response.data;
    },
    (error: AxiosError<any>) => {
        if (error.response?.status === 401) {
            useAuthStore.getState().logout();
            window.location.href = '/login';
        }

        const message = error.response?.data?.error?.message
            || error.response?.data?.detail
            || error.message
            || 'An unexpected error occurred';

        const code = error.response?.data?.error?.code;
        const status = error.response?.status;

        throw new AppError(message, code, status);
    }
);
