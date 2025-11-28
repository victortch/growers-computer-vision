"use client"

import {
    ColumnDef,
    flexRender,
    getCoreRowModel,
    getExpandedRowModel,
    getPaginationRowModel,
    useReactTable,
} from "@tanstack/react-table"

import {
    Table,
    TableBody,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
} from "@/components/ui/table"
import { Button } from "@/components/ui/button"
import { ChevronDown, ChevronUp } from "lucide-react"
import React, { useEffect } from "react"
import { SampleImagesDataTable } from "./sample_images_table"
import getSampleImagesColumns from "../_types/image_table_columns"
import Paginator from "../_pagination/paginator"
import { Sample } from "../_types/sample_table_columns"

interface DataTableProps<TData, TValue> {
    columns: ColumnDef<TData, TValue>[]
    data: TData[]
    totalRows: number,
    fetchData: Function,
    pageSize: number,
    dateFilter: Date | undefined,
    categoryFilter: string
}

export function DataTable<TData, TValue>({
    columns,
    data,
    fetchData,
    totalRows,
    pageSize,
    dateFilter,
    categoryFilter
}: DataTableProps<Sample, TValue>) {
    const [expanded, setExpanded] = React.useState({});

    const table = useReactTable({
        data: data,
        manualPagination: true,
        columns: columns,
        getCoreRowModel: getCoreRowModel(),
        getPaginationRowModel: getPaginationRowModel(),
        getExpandedRowModel: getExpandedRowModel(),
        onExpandedChange: setExpanded,
        getRowCanExpand: () => true,
        state: {
            expanded: expanded,
        },
    })

    useEffect(() => {
        table.setPageIndex(0)
    }, [dateFilter,categoryFilter])

    function onPageChange(pageNumber: number = 1) {
        const newPageNumber = pageNumber - 1;
        table.setPageIndex(newPageNumber)
        fetchData(newPageNumber)
        setExpanded(false)
    }

    return (
        <div>
            <div className="rounded-md border">
                <Table>
                    <TableHeader>
                        {table.getHeaderGroups().map((headerGroup) => (
                            <TableRow key={headerGroup.id}>
                                {headerGroup.headers.map((header) => {
                                    return (
                                        <TableHead key={header.id} className="text-wrap">
                                            {header.isPlaceholder
                                                ? null
                                                : flexRender(
                                                    header.column.columnDef.header,
                                                    header.getContext()
                                                )}
                                        </TableHead>
                                    )
                                })}
                            </TableRow>
                        ))}
                    </TableHeader>
                    <TableBody>
                        {table.getRowModel() && table.getRowModel().rows?.length ? (
                            table.getRowModel().rows.map((row) => (
                                <React.Fragment key={row.id}>
                                    <TableRow
                                        key={row.id}
                                        data-state={row.getIsSelected() && "selected"}
                                    >
                                        {row.getVisibleCells().map((cell) => (
                                            <TableCell key={cell.id}>
                                                {flexRender(cell.column.columnDef.cell, cell.getContext())}
                                            </TableCell>
                                        ))}
                                        <TableCell>
                                            <Button variant="ghost" className="h-8 w-8 p-0" onClick={row.getToggleExpandedHandler()}>
                                                {row.getIsExpanded() ? <ChevronUp /> : <ChevronDown />}
                                            </Button>
                                        </TableCell>
                                    </TableRow>
                                    {row.getIsExpanded() && (
                                        <TableRow>
                                            <TableCell colSpan={columns.length + 1}>
                                                <SampleImagesDataTable columns={getSampleImagesColumns(fetchData, row.original.id)} data={row.original.images} fetchData={fetchData} />
                                            </TableCell>
                                        </TableRow>
                                    )}
                                </React.Fragment>
                            ))
                        ) : (
                            <TableRow>
                                <TableCell colSpan={columns.length} className="h-24 text-center">
                                    No results.
                                </TableCell>
                            </TableRow>
                        )}
                    </TableBody>
                </Table>
            </div>
            <div className="flex items-center justify-between pt-4 px-10">
                <Paginator
                    currentPage={table.getState().pagination.pageIndex + 1}
                    totalPages={Math.ceil((totalRows === 0 ? 1 : totalRows) / pageSize)}
                    onPageChange={onPageChange}
                    showPreviousNext
                />
            </div>
        </div>
    )
}
