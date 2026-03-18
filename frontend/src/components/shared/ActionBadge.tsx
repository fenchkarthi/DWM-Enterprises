import React from 'react';
import { cn } from '@/lib/utils';

export function ActionBadge({ action, className }: { action: string; className?: string }) {
    let colorClass = 'bg-slate-100 text-slate-600';
    const a = action.toLowerCase();

    if (a.includes('approved') || a.includes('resolved') || a.includes('completed')) {
        colorClass = 'bg-green-50 text-action-approved border border-green-200';
    } else if (a.includes('created') || a.includes('submitted')) {
        colorClass = 'bg-blue-50 text-action-created border border-blue-200';
    } else if (a.includes('updated') || a.includes('modified') || a.includes('edited')) {
        colorClass = 'bg-amber-50 text-action-updated border border-amber-200';
    } else if (a.includes('published')) {
        colorClass = 'bg-cyan-50 text-action-published border border-cyan-200';
    } else if (a.includes('linked')) {
        colorClass = 'bg-purple-50 text-action-linked border border-purple-200';
    } else if (a.includes('rejected') || a.includes('deleted') || a.includes('removed')) {
        colorClass = 'bg-red-50 text-action-rejected border border-red-200';
    }

    const label = action.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());

    return (
        <span className={cn('inline-flex px-1.5 py-0.5 rounded text-[11px] font-medium leading-tight', colorClass, className)}>
            {label}
        </span>
    );
}
