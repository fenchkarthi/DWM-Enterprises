import React from 'react';

interface AbilityGateProps {
    condition: boolean;
    children: React.ReactNode;
    fallback?: React.ReactNode;
}

/**
 * ABAC Gateway for rendering UI based on an arbitrary state/attribute condition.
 */
export function AbilityGate({ condition, children, fallback = null }: AbilityGateProps) {
    if (!condition) {
        return <>{fallback}</>;
    }

    return <>{children}</>;
}
