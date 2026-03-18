import React from 'react';
import { cn } from '@/lib/utils';

interface MetricCardProps {
    title: string;
    value: number | string;
    trend?: string;
    icon?: React.ReactNode;
    alert?: boolean;
}

export function MetricCard({ title, value, trend, icon, alert }: MetricCardProps) {
    return (
        <div className={cn(
            'bg-card rounded-lg border p-4 shadow-sm flex flex-col gap-2',
            alert && 'border-red-200 bg-red-50/30'
        )}>
            <div className="flex items-center justify-between text-slate-500">
                <span className="text-xs font-semibold uppercase tracking-wider">{title}</span>
                {icon && <div className={cn('text-slate-400', alert && 'text-red-400')}>{icon}</div>}
            </div>
            <div className="flex items-end gap-2">
                <span className={cn('text-3xl font-bold leading-none', alert ? 'text-red-600' : 'text-slate-900')}>{value}</span>
                {trend && (
                    <span className={cn('text-sm font-medium mb-0.5', trend.startsWith('+') ? 'text-emerald-600' : 'text-slate-500')}>
                        {trend}
                    </span>
                )}
            </div>
        </div>
    );
}
