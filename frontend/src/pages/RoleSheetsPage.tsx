import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useUIStore } from '@/stores/ui.store';
import { DataTable } from '@/components/shared/DataTable';
import { StatusBadge } from '@/components/shared/StatusBadge';
import { ColumnDef } from '@tanstack/react-table';
import { Search, Plus } from 'lucide-react';
import { roleSheetService } from '@/features/rolesheets/services/rolesheet.service';
import { UIRoleSheet } from '@/types';

export function RoleSheetsPage() {
    const { setPageTitle } = useUIStore();
    const navigate = useNavigate();
    const [data, setData] = useState<UIRoleSheet[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        setPageTitle('Role Sheets');
        loadData();
    }, [setPageTitle]);

    const loadData = async () => {
        setLoading(true);
        try {
            const result = await roleSheetService.list();
            setData(result);
        } finally {
            setLoading(false);
        }
    };

    const columns: ColumnDef<UIRoleSheet>[] = [
        {
            accessorKey: 'positionName',
            header: 'Position Title',
            cell: info => (
                <button
                    onClick={() => navigate(`/role-sheets/${info.row.original.id}`)}
                    className="font-medium text-blue-600 hover:text-blue-800"
                >
                    {info.getValue() as string}
                </button>
            )
        },
        {
            accessorKey: 'responsibilities',
            header: 'Responsibilities',
            cell: info => {
                const val = info.getValue();
                return Array.isArray(val) ? val.length : val;
            }
        },
        { accessorKey: 'last_updated', header: 'Last Updated', cell: info => <span className="text-slate-500">{info.getValue() as string || 'N/A'}</span> },
        { accessorKey: 'status', header: 'Status', cell: info => <StatusBadge status={info.getValue() as string} /> },
    ];

    return (
        <div className="flex flex-col h-[calc(100vh-8rem)] gap-4">
            <div className="flex items-center justify-between">
                <div className="relative w-72">
                    <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
                    <input
                        type="text"
                        placeholder="Search by position..."
                        className="w-full pl-9 pr-4 py-2 border rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-primary"
                    />
                </div>
                <button className="flex items-center gap-2 bg-primary text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-primaryHover transition-colors">
                    <Plus className="w-4 h-4" />
                    Create Role Sheet
                </button>
            </div>

            <div className="flex-1 min-h-0 bg-white rounded-lg border border-slate-200 overflow-hidden">
                <DataTable
                    columns={columns}
                    data={data}
                    pagination
                />
            </div>
        </div>
    );
}
