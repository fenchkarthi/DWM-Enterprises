import React from 'react';
import { useAuthStore } from '@/stores/auth.store';

interface PermissionGateProps {
    permission: string;
    children: React.ReactNode;
    fallback?: React.ReactNode;
}

/**
 * RBAC Gateway for rendering UI based on the current user's permissions.
 * Currently simulates permission checks based on user's role.
 */
export function PermissionGate({ permission, children, fallback = null }: PermissionGateProps) {
    const { user } = useAuthStore();

    // Simple mock implementation for RBAC check.
    // In production, this would check against a decoded JWT scope or permissions array.
    const hasPermission = React.useMemo(() => {
        if (!user) return false;

        // Admin gets all permissions
        if (user.role?.toLowerCase().includes('admin')) return true;

        // Simulating some allowed permissions based on standard role
        if (user.role?.toLowerCase() === 'process owner') {
            return !permission.includes('admin') && !permission.includes('delete');
        }

        return true; // Default fallback for dev mock mode
    }, [user, permission]);

    if (!hasPermission) {
        return <>{fallback}</>;
    }

    return <>{children}</>;
}
