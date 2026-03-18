import { z } from 'zod';

const envSchema = z.object({
    VITE_API_BASE_URL: z.string().url().default('http://localhost:8000'),
    VITE_USE_MOCK: z.string().transform((val) => val === 'true').default('true'),
    VITE_TENANT_ID: z.string().uuid().default('00000000-0000-0000-0000-000000000001'),
});

const _env = envSchema.parse({
    VITE_API_BASE_URL: import.meta.env.VITE_API_BASE_URL,
    VITE_USE_MOCK: import.meta.env.VITE_USE_MOCK,
    VITE_TENANT_ID: import.meta.env.VITE_TENANT_ID,
});

export const env = _env;
