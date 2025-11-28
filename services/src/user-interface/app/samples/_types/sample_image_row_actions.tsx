import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { Row } from "@tanstack/react-table";
import { useState } from "react";
import { ResponsiveDialog } from "../_dialogs/reponsive_dialog";
import { Button } from "@/components/ui/button";
import { MoreHorizontal } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { SampleImage } from "./image_table_columns";
import { updateImage } from "../_repository/sample_image_repository";
import UpdateImageForm from "../_dialogs/update_sample_image_form";
import Link from "next/link";
import { useRouter } from "next/navigation";

interface DataTableRowActionsProps<TData> {
    row: Row<TData>,
    sampleId: string,
    refreshSampleTable: Function
}

export function SampleImageTableRowActions({
    row,
    sampleId,
    refreshSampleTable
}: DataTableRowActionsProps<SampleImage>) {
    const router = useRouter()
    const [isEditOpen, setIsEditOpen] = useState(false);
    const sampleImage = row.original
    const validity = sampleImage.valid
    const validityButtonText = sampleImage.valid ? "Invalidate image" : "Restore image"
    const examinePage = `/examine/${sampleId}/${sampleImage.id}`
    const { toast } = useToast();


    function validityChange(imageId: string, isValid: boolean) {
        const body = { "valid": isValid }
        updateImage(imageId, body).then((result) => {
            if (result) {
                refreshSampleTable(-1)
            }
            toast({
                title: result ? "Success!" : "Error!",
                description: result ? `Successfully invalidated image ${imageId}` : `There was an error in invalidating image with id ${imageId}`,
                variant: result ? "success" : "error"
            })
        }).catch(()=> router.push("/api/microsoft/login"))
    }

    return (
        <>
            <ResponsiveDialog
                isOpen={isEditOpen}
                setIsOpen={setIsEditOpen}
                title="Update image"
            >
                <UpdateImageForm dialogControl={setIsEditOpen} refreshSampleTable={refreshSampleTable} image={row.original} />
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
                    <Link href={examinePage}><DropdownMenuItem>View</DropdownMenuItem></Link>
                    <DropdownMenuItem onClick={() => setIsEditOpen(true)}>Edit</DropdownMenuItem>
                    <DropdownMenuItem onClick={() => validityChange(sampleImage.id, !validity)}>{validityButtonText}</DropdownMenuItem>

                    <DropdownMenuItem
                        onClick={() => navigator.clipboard.writeText(sampleImage.id)}
                    >
                        Copy sample ID
                    </DropdownMenuItem>

                </DropdownMenuContent>
            </DropdownMenu>
        </>
    );
}