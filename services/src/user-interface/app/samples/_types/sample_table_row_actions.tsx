import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { Row } from "@tanstack/react-table";
import { useState } from "react";
import { ResponsiveDialog } from "../_dialogs/reponsive_dialog";
import { Button } from "@/components/ui/button";
import { MoreHorizontal } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { validityChangeSample } from "../_repository/sample_repository";
import { Sample } from "./sample_table_columns";
import SampleForm from "../_dialogs/create_sample_form";
import Link from "next/link";
import { useRouter } from "next/navigation";

interface DataTableRowActionsProps<TData> {
    row: Row<TData>,
    refreshSampleTable: Function
}

export function SampleTableRowActions({
    row,
    refreshSampleTable
}: DataTableRowActionsProps<Sample>) {
    const router = useRouter()
    const [isEditOpen, setIsEditOpen] = useState(false);
    const sample = row.original
    const validity = sample.valid
    const validityButtonText = sample.valid ? "Invalidate sample" : "Restore sample"
    const samplePage = `/examine/${sample.id}`
    const { toast } = useToast();


    function validityChange(sample_id: string, isValid: boolean) {
        validityChangeSample(sample_id, isValid).then((result) => {
            if (result) {
                refreshSampleTable(-1)
            }
            toast({
                title: result ? "Success!" : "Error!",
                description: result ? `Successfully changed validity of sample ${sample_id}` : `There was an error in changing sample with id ${sample_id}`,
                variant: result ? "success" : "error"
            })
        }).catch(() => router.push("/api/microsoft/login"))
    }

    return (
        <>
            <ResponsiveDialog
                isOpen={isEditOpen}
                setIsOpen={setIsEditOpen}
                title="Update sample"
            >
                <SampleForm dialogControl={setIsEditOpen} refreshSampleTable={refreshSampleTable} valueToUpdate={row.original} />
            </ResponsiveDialog>
            <DropdownMenu>
                <DropdownMenuTrigger asChild>
                    <Button variant="ghost" className="h-8 w-8 p-0">
                        <span className="sr-only">Open menu</span>
                        <MoreHorizontal className="h-4 w-4" />
                    </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end">
                    <DropdownMenuLabel>Actions</DropdownMenuLabel>
                    <DropdownMenuSeparator />
                    <Link href={samplePage}><DropdownMenuItem>View</DropdownMenuItem></Link>
                    <DropdownMenuItem onClick={() => setIsEditOpen(true)}>Edit</DropdownMenuItem>
                    <DropdownMenuItem
                        onClick={() => navigator.clipboard.writeText(sample.id)}
                    >
                        Copy sample ID
                    </DropdownMenuItem>

                    <DropdownMenuItem onClick={() => validityChange(sample.id, !validity)}>{validityButtonText}</DropdownMenuItem>
                </DropdownMenuContent>
            </DropdownMenu>
        </>
    );
}