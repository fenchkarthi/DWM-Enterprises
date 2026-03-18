import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { authService } from '@/services/api/auth.service';

interface AuthUser {
    id: string;
    email: string;
    role: string;
    positionId?: string;
    username?: string;
}

interface AuthState {
    token: string | null;
    tenantId: string | null;
    user: AuthUser | null;
    isAuthenticated: boolean;
    login: (credentials: any, tenantId: string) => Promise<void>;
    logout: () => void;
    setToken: (token: string, tenantId: string) => void;
    fetchUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>()(
    persist(
        (set, get) => ({
            token: null,
            tenantId: null,
            user: null,
            isAuthenticated: false,

            login: async (credentials, tenantId) => {
                const res = await authService.login(credentials, tenantId);
                if (res?.data?.access_token) {
                    set({
                        token: res.data.access_token,
                        tenantId,
                        isAuthenticated: true
                    });
                    await get().fetchUser();
                } else {
                    throw new Error('Login failed: No access token received');
                }
            },

            logout: () => {
                set({ token: null, tenantId: null, user: null, isAuthenticated: false });
            },

            setToken: (token, tenantId) => {
                set({ token, tenantId, isAuthenticated: true });
            },

            fetchUser: async () => {
                const res = await authService.getMe();
                if (res?.data) {
                    set({
                        user: {
                            id: res.data.user_account_id,
                            email: res.data.email,
                            role: res.data.role,
                            username: res.data.username
                        }
                    });
                }
            }
        }),
        {
            name: 'dwm-auth-storage',
            partialize: (state) => ({
                token: state.token,
                tenantId: state.tenantId,
                user: state.user,
                isAuthenticated: state.isAuthenticated
            }),
        }
    )
);
