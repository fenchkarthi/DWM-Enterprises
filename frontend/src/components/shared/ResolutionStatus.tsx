import React from 'react';
import { cn } from '@/lib/utils';

export type ResolutionState = 'Resolved' | 'Not Resolved' | 'Ownership Gap' | 'Invalid Context';

export function ResolutionStatus({ status, className }: { status: ResolutionState; className?: string }) {
    let dotColor = 'bg-slate-400';
    let textColor = 'text-slate-600';

    if (status === 'Resolved') {
        dotColor = 'bg-resolution-resolved-dot'; textColor = 'text-resolution-resolved-text';
    } else if (status === 'Not Resolved') {
        dotColor = 'bg-resolution-notResolved-dot'; textColor = 'text-resolution-notResolved-text';
    } else if (status === 'Ownership Gap') {
        dotColor = 'bg-resolution-gap-dot'; textColor = 'text-resolution-gap-text';
    } else if (status === 'Invalid Context') {
        dotColor = 'bg-resolution-invalidCtx-dot'; textColor = 'text-resolution-invalidCtx-text';
    }

    return (
        <div className={cn('flex items-center gap-1.5', className)}>
            <span className={cn('h-1.5 w-1.5 rounded-full flex-shrink-0', dotColor)} />
            <span className={cn('text-sm font-medium leading-none', textColor)}>{status}</span>
        </div>
    );
}
