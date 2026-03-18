import React from 'react';
import { cn } from '@/lib/utils';
import { UserAvatar } from './UserAvatar';
import { TypeBadge } from './TypeBadge';
import { AlertCircle } from 'lucide-react';

interface OwnershipCardProps {
    entityType: any;
    entityName: string;
    positionName: string;
    issue: 'NO_ASSIGNMENT' | 'INVALID_CONTEXT' | 'VACANT_POSITION';
}

export function OwnershipCard({ entityType, entityName, positionName, issue }: OwnershipCardProps) {
    let issueText = '';
    if (issue === 'NO_ASSIGNMENT') issueText = 'No active primary assignment for position.';
    else if (issue === 'INVALID_CONTEXT') issueText = 'Owner context does not match current selection.';
    else if (issue === 'VACANT_POSITION') issueText = 'Position is currently vacant.';

    return (
        <div className="flex flex-col gap-2 p-3 bg-red-50/50 border border-red-100 rounded-lg">
            <div className="flex items-start justify-between">
                <div className="flex items-center gap-2">
                    <TypeBadge type={entityType} />
                    <span className="text-sm font-semibold text-slate-900">{entityName}</span>
                </div>
                <AlertCircle className="w-4 h-4 text-red-500 flex-shrink-0 mt-0.5" />
            </div>

            <div className="flex flex-col gap-1 ml-1 mt-1">
                <div className="text-xs text-slate-600 flex items-center gap-1.5">
                    <span className="font-medium">Owner:</span>
                    {positionName}
                </div>
                <div className="text-xs text-red-600 font-medium bg-red-100/50 px-2 py-1 rounded inline-flex w-fit mt-1">
                    {issueText}
                </div>
            </div>
        </div>
    );
}
