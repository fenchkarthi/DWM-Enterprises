import React from 'react';
import { cn } from '@/lib/utils';
import { StandardLifecycleStatus, AbnormalityStatus, ApprovalStatus } from '@/types';

type AnyStatus = StandardLifecycleStatus | AbnormalityStatus | ApprovalStatus | string;

export function StatusBadge({ status, className }: { status: AnyStatus; className?: string }) {
    let bgColor = 'bg-status-draft';
    let textColor = 'text-status-draft';
    let borderColor = 'border-status-draft';
    let label = status?.replace(/_/g, ' ') || 'UNKNOWN';

    const s = status?.toUpperCase() || '';

    if (['EFFECTIVE', 'COMPLETE', 'ACTIVE', 'APPROVED', 'RESOLVED'].includes(s)) {
        bgColor = 'bg-status-effective';
        textColor = 'text-status-effective';
        borderColor = 'border-status-effective';
    } else if (['SUBMITTED', 'PENDING', 'PENDING_DOCUMENTATION'].includes(s)) {
        bgColor = 'bg-status-submitted';
        textColor = 'text-status-submitted';
        borderColor = 'border-status-submitted';
    } else if (['UNDER_REVIEW', 'OPEN_RCA', 'REQUESTS_CHANGES', 'IN_PROGRESS'].includes(s)) {
        bgColor = 'bg-status-underReview';
        textColor = 'text-status-underReview';
        borderColor = 'border-status-underReview';
    } else if (['SUPERSEDED', 'ON_HOLD'].includes(s)) {
        bgColor = 'bg-status-superseded';
        textColor = 'text-status-superseded';
        borderColor = 'border-status-superseded';
    } else if (['RETIRED', 'REJECTED', 'OPEN', 'ABORTED'].includes(s)) {
        bgColor = 'bg-status-retired';
        textColor = 'text-status-retired';
        borderColor = 'border-status-retired';
    } else if (['DRAFT'].includes(s)) {
        bgColor = 'bg-status-draft';
        textColor = 'text-status-draft';
        borderColor = 'border-status-draft';
    }

    // Formatting case: convert to Title Case
    label = label.split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase()).join(' ');

    return (
        <span
            className={cn(
                'inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold border',
                bgColor,
                textColor,
                borderColor,
                className
            )}
        >
            {label}
        </span>
    );
}
