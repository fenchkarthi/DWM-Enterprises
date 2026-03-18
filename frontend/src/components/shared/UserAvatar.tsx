import React from 'react';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { cn } from '@/lib/utils';
import { UIPerson } from '@/types';

export function UserAvatar({ user, className, showName = false, subtext }: { user?: Partial<UIPerson>; className?: string; showName?: boolean; subtext?: string }) {
    if (!user || (!user.full_name && !user.initials)) {
        return (
            <Avatar className={cn('h-8 w-8', className)}>
                <AvatarFallback className="bg-slate-100 text-slate-400">?</AvatarFallback>
            </Avatar>
        );
    }

    const initials = user.initials || user.full_name?.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase() || 'U';

    // Map avatarColor to tailwind utility
    let colorClass = 'bg-slate-100 text-slate-700';
    switch (user.avatarColor) {
        case 'blue': colorClass = 'bg-blue-100 text-blue-700'; break;
        case 'purple': colorClass = 'bg-purple-100 text-purple-700'; break;
        case 'amber': colorClass = 'bg-amber-100 text-amber-700'; break;
        case 'teal': colorClass = 'bg-teal-100 text-teal-700'; break;
        case 'green': colorClass = 'bg-green-100 text-green-700'; break;
        case 'rose': colorClass = 'bg-rose-100 text-rose-700'; break;
        case 'indigo': colorClass = 'bg-indigo-100 text-indigo-700'; break;
        case 'sky': colorClass = 'bg-sky-100 text-sky-700'; break;
        case 'orange': colorClass = 'bg-orange-100 text-orange-700'; break;
        case 'fuchsia': colorClass = 'bg-fuchsia-100 text-fuchsia-700'; break;
        case 'cyan': colorClass = 'bg-cyan-100 text-cyan-700'; break;
    }

    const avatar = (
        <Avatar className={cn('h-8 w-8', className)}>
            <AvatarFallback className={cn('font-medium text-xs', colorClass)}>
                {initials}
            </AvatarFallback>
        </Avatar>
    );

    if (showName) {
        return (
            <div className="flex items-center gap-2">
                {avatar}
                <div className="flex flex-col">
                    <span className="text-sm font-medium text-slate-900 leading-none">{user.full_name}</span>
                    {subtext && <span className="text-xs text-slate-500 mt-0.5 leading-none">{subtext}</span>}
                </div>
            </div>
        );
    }

    return avatar;
}
