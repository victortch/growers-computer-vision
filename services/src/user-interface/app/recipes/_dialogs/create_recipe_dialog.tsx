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
import RecipeForm from "./create_recipe_form";
export default function CreateRecipeDialogCreate({ refreshRecipeTable }: { refreshRecipeTable: Function }) {
    const [open, setOpen] = useState(false);

    return (
        <Dialog open={open} onOpenChange={setOpen}>
            <DialogTrigger asChild>
                <Button>Create New Recipe</Button>
            </DialogTrigger>
            <DialogContent className="max-h-[90vh] max-w-[90vh] overflow-y-auto">
                <DialogHeader>
                    <DialogTitle>Create recipe</DialogTitle>
                    <DialogDescription>
                        Create new recipe here. Click create when you're done.
                    </DialogDescription>
                </DialogHeader>
                <RecipeForm dialogControl={setOpen} refreshRecipeTable={refreshRecipeTable} />

            </DialogContent>
        </Dialog>


    )
}