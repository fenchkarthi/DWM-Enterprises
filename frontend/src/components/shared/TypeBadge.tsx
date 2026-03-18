import React from 'react';
import { cn } from '@/lib/utils';
import { FileText, Link, Shield, Activity, Users, LayoutDashboard, Cog, AlertTriangle } from 'lucide-react';

type EntityType = 'SOP' | 'PFC' | 'RoleSheet' | 'Process' | 'Measure' | 'Position' | 'Person' | 'Assignment' | 'KPI' | 'MP' | 'MOP' | 'CP' | 'GAP';

export function TypeBadge({ type, showLabel = true, className }: { type: EntityType; showLabel?: boolean; className?: string }) {
    let bgColor = 'bg-slate-100';
    let textColor = 'text-slate-600';
    let Icon = FileText;

    switch (type) {
        case 'SOP':
        case 'PFC':
            bgColor = 'bg-type-sop'; textColor = 'text-type-sop'; Icon = FileText; break;
        case 'RoleSheet':
            bgColor = 'bg-type-rolesheet'; textColor = 'text-type-rolesheet'; Icon = Shield; break;
        case 'Measure':
        case 'Process':
            bgColor = 'bg-type-measure'; textColor = 'text-type-measure'; Icon = Activity; break;
        case 'Position':
            bgColor = 'bg-type-position'; textColor = 'text-type-position'; Icon = LayoutDashboard; break;
        case 'Person':
            bgColor = 'bg-type-person'; textColor = 'text-type-person'; Icon = Users; break;
        case 'Assignment':
            bgColor = 'bg-type-assignment'; textColor = 'text-type-assignment'; Icon = Link; break;
        case 'KPI':
            bgColor = 'bg-type-kpi'; textColor = 'text-type-kpi'; Icon = Activity; break;
        case 'MP':
            bgColor = 'bg-type-mp'; textColor = 'text-type-mp'; Icon = Cog; break;
        case 'MOP':
            bgColor = 'bg-type-mop'; textColor = 'text-type-mop'; Icon = Cog; break;
        case 'CP':
            bgColor = 'bg-type-cp'; textColor = 'text-type-cp'; Icon = Cog; break;
        case 'GAP':
            bgColor = 'bg-type-gap'; textColor = 'text-type-gap'; Icon = AlertTriangle; break;
    }

    return (
        <span
            className={cn(
                'inline-flex items-center gap-1 px-2 py-0.5 rounded font-mono text-xs font-medium uppercase',
                bgColor,
                textColor,
                className
            )}
        >
            <Icon className="w-3.5 h-3.5" />
            {showLabel && type}
        </span>
    );
}
