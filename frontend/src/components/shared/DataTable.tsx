import React, { useState } from 'react';
import {
    useReactTable,
    getCoreRowModel,
    flexRender,
    ColumnDef,
    Row,
    getPaginationRowModel,
    getSortedRowModel,
    SortingState
} from '@tanstack/react-table';
import { cn } from '@/lib/utils';
import { ChevronDown, ChevronUp, ChevronsUpDown, ChevronLeft, ChevronRight } from 'lucide-react';

interface DataTableProps<TData, TValue> {
    columns: ColumnDef<TData, TValue>[];
    data: TData[];
    onRowClick?: (row: TData) => void;
    selectedRowId?: string | null;
    getRowId?: (row: TData) => string;
    className?: string;
    pagination?: boolean;
}

export function DataTable<TData, TValue>({
    columns,
    data,
    onRowClick,
    selectedRowId,
    getRowId,
    className,
    pagination = false
}: DataTableProps<TData, TValue>) {
    const [sorting, setSorting] = useState<SortingState>([]);

    const table = useReactTable({
        data,
        columns,
        getCoreRowModel: getCoreRowModel(),
        getPaginationRowModel: pagination ? getPaginationRowModel() : undefined,
        getSortedRowModel: getSortedRowModel(),
        state: {
            sorting,
        },
        onSortingChange: setSorting,
        getRowId: getRowId ? (row: any) => getRowId(row) : undefined,
    });

    return (
        <div className={cn("flex flex-col h-full overflow-hidden bg-card border rounded-lg shadow-sm", className)}>
            <div className="flex-1 overflow-auto">
                <table className="w-full text-sm text-left">
                    <thead className="text-xs text-slate-500 uppercase bg-slate-50/80 sticky top-0 z-10 shadow-sm backdrop-blur-sm">
                        {table.getHeaderGroups().map((headerGroup) => (
                            <tr key={headerGroup.id}>
                                {headerGroup.headers.map((header) => {
                                    return (
                                        <th key={header.id} className="px-4 py-3 font-semibold tracking-wider border-b">
                                            {header.isPlaceholder ? null : (
                                                <div
                                                    className={cn("flex items-center gap-1", header.column.getCanSort() && "cursor-pointer select-none hover:text-slate-800")}
                                                    onClick={header.column.getToggleSortingHandler()}
                                                >
                                                    {flexRender(
                                                        header.column.columnDef.header,
                                                        header.getContext()
                                                    )}
                                                    {{
                                                        asc: <ChevronUp className="w-3.5 h-3.5 text-primary" />,
                                                        desc: <ChevronDown className="w-3.5 h-3.5 text-primary" />
                                                    }[header.column.getIsSorted() as string] ?? (
                                                            header.column.getCanSort() ? <ChevronsUpDown className="w-3.5 h-3.5 text-slate-300" /> : null
                                                        )}
                                                </div>
                                            )}
                                        </th>
                                    );
                                })}
                            </tr>
                        ))}
                    </thead>
                    <tbody className="divide-y divide-border">
                        {table.getRowModel().rows?.length ? (
                            table.getRowModel().rows.map((row) => {
                                const isSelected = selectedRowId && row.id === selectedRowId;
                                return (
                                    <tr
                                        key={row.id}
                                        onClick={() => onRowClick?.(row.original)}
                                        className={cn(
                                            'transition-colors hover:bg-slate-50',
                                            onRowClick && 'cursor-pointer',
                                            isSelected && 'bg-blue-50/50 hover:bg-blue-50/80'
                                        )}
                                    >
                                        {row.getVisibleCells().map((cell) => (
                                            <td key={cell.id} className={cn("px-4 py-2.5", isSelected && "border-blue-100")}>
                                                {flexRender(cell.column.columnDef.cell, cell.getContext())}
                                            </td>
                                        ))}
                                    </tr>
                                );
                            })
                        ) : (
                            <tr>
                                <td colSpan={columns.length} className="h-24 text-center text-slate-500 italic">
                                    No results.
                                </td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>

            {/* Pagination Footer */}
            {pagination && table.getPageCount() > 1 && (
                <div className="flex items-center justify-between px-4 py-2 border-t bg-slate-50 text-xs text-slate-500">
                    <div>
                        Showing <span className="font-medium text-slate-900">{table.getState().pagination.pageIndex * table.getState().pagination.pageSize + 1}</span> to <span className="font-medium text-slate-900">{Math.min((table.getState().pagination.pageIndex + 1) * table.getState().pagination.pageSize, table.getFilteredRowModel().rows.length)}</span> of <span className="font-medium text-slate-900">{table.getFilteredRowModel().rows.length}</span> results
                    </div>
                    <div className="flex items-center gap-2">
                        <button
                            onClick={() => table.previousPage()}
                            disabled={!table.getCanPreviousPage()}
                            className="p-1 rounded bg-white border text-slate-600 hover:bg-slate-100 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            <ChevronLeft className="w-4 h-4" />
                        </button>
                        <span className="font-medium text-slate-900">
                            Page {table.getState().pagination.pageIndex + 1} of {table.getPageCount()}
                        </span>
                        <button
                            onClick={() => table.nextPage()}
                            disabled={!table.getCanNextPage()}
                            className="p-1 rounded bg-white border text-slate-600 hover:bg-slate-100 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            <ChevronRight className="w-4 h-4" />
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}
