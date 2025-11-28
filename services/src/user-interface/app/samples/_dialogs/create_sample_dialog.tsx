"use client"

import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogHeader,
    DialogTitle,
    DialogTrigger
} from "@/components/ui/dialog"

import { Button } from "@/components/ui/button"
import { useState } from "react"
import SampleForm from "./create_sample_form";
export default function CreateSampleDialogCreate({ refreshSampleTable }: { refreshSampleTable: Function }) {
    const [open, setOpen] = useState(false);

    return (
        <Dialog open={open} onOpenChange={setOpen}>
            <DialogTrigger asChild>
                <Button>Create New Sample</Button>
            </DialogTrigger>
            <DialogContent className="max-h-[90vh] max-w-[90vh] overflow-y-auto">
                <DialogHeader>
                    <DialogTitle>Create crate</DialogTitle>
                    <DialogDescription>
                        Create new crate here. Click create when you're done.
                    </DialogDescription>
                </DialogHeader>
                <SampleForm dialogControl={setOpen} refreshSampleTable={refreshSampleTable} />

            </DialogContent>
        </Dialog>


    )
}