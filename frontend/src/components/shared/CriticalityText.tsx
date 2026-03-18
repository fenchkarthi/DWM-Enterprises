import React from 'react';
import { cn } from '@/lib/utils';
import { Criticality } from '@/types';

export function CriticalityText({ criticality, className }: { criticality: Criticality | string; className?: string }) {
    let colorClass = 'text-slate-500';
    let formatted = criticality?.toUpperCase() || 'UNKNOWN';

    switch (formatted) {
        case 'CRITICAL': colorClass = 'text-criticality-critical'; break;
        case 'HIGH': colorClass = 'text-criticality-high'; break;
        case 'MEDIUM': colorClass = 'text-criticality-medium'; break;
        case 'LOW': colorClass = 'text-criticality-low'; break;
    }

    // Format to Title Case
    formatted = formatted.charAt(0).toUpperCase() + formatted.slice(1).toLowerCase();

    return <span className={cn('font-medium', colorClass, className)}>{formatted}</span>;
}
