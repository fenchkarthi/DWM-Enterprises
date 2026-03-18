import React from 'react';
import { cn } from '@/lib/utils';
import { X } from 'lucide-react';

interface PreviewPanelProps {
    isOpen: boolean;
    onClose: () => void;
    title: React.ReactNode;
    subtitle?: React.ReactNode;
    children: React.ReactNode;
    actions?: React.ReactNode;
    className?: string;
    width?: 'w-80' | 'w-96' | 'w-[400px]' | 'w-[500px]';
}

export function PreviewPanel({
    isOpen,
    onClose,
    title,
    subtitle,
    children,
    actions,
    className,
    width = 'w-80'
}: PreviewPanelProps) {
    if (!isOpen) return null;

    return (
        <div className={cn('h-full bg-card border-l flex flex-col shadow-sm transition-all duration-300 ease-in-out', width, className)}>
            <div className="flex items-start justify-between p-4 border-b">
                <div className="space-y-1 overflow-hidden pr-2">
                    <div className="text-sm font-semibold text-slate-900 truncate">{title}</div>
                    {subtitle && <div className="text-xs text-slate-500 truncate">{subtitle}</div>}
                </div>
                <button
                    onClick={onClose}
                    className="p-1 rounded-md text-slate-400 hover:text-slate-600 hover:bg-slate-100 flex-shrink-0"
                >
                    <X className="w-4 h-4" />
                </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-6">
                {children}
            </div>

            {actions && (
                <div className="p-4 border-t bg-slate-50 flex gap-2 justify-end">
                    {actions}
                </div>
            )}
        </div>
    );
}

export function PreviewSection({ title, children, className }: { title: string; children: React.ReactNode; className?: string }) {
    return (
        <div className={cn('space-y-2', className)}>
            <h4 className="text-xs font-semibold text-slate-900 uppercase tracking-wider">{title}</h4>
            <div className="space-y-2.5">
                {children}
            </div>
        </div>
    );
}

export function PreviewField({ label, value }: { label: string; value: React.ReactNode }) {
    return (
        <div className="grid grid-cols-3 gap-2 text-sm">
            <span className="text-slate-500 col-span-1">{label}</span>
            <span className="text-slate-900 font-medium col-span-2">{value || <span className="text-slate-400 italic">None</span>}</span>
        </div>
    );
}
