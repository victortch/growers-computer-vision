import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { Row } from "@tanstack/react-table";
import { useState } from "react";
import { ResponsiveDialog } from "../_dialogs/responsive_dialog";
import { Button } from "@/components/ui/button";
import { MoreHorizontal } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { activityChangeRecipe } from "../_repository/recipe_repository";
import { Recipe } from "./recipe_table_columns";
import { useRouter } from "next/navigation";
import RecipeForm from "../_dialogs/create_recipe_form";

interface DataTableRowActionsProps<TData> {
    row: Row<TData>,
    refreshRecipeTable: Function
}

export function RecipeTableRowActions({
    row,
    refreshRecipeTable
}: DataTableRowActionsProps<Recipe>) {
    const router = useRouter()
    const [isEditOpen, setIsUpdateOpen] = useState(false);
    const recipe = row.original
    const activity = recipe.active

    const activityButtonText = recipe.active ? "Deactivate recipe" : "Activate recipe"
    const { toast } = useToast();


    function activityRecipeChange(recipe_id: string, isActive: boolean) {
        activityChangeRecipe(recipe_id, isActive).then((result) => {
            if (result) {
                refreshRecipeTable(-1)
            }
            toast({
                title: result ? "Success!" : "Error!",
                description: result ? `Successfully changed the activity of recipe ${recipe_id}` : `There was an error in changing sample with id ${recipe_id}`,
                variant: result ? "success" : "error"
            })
        }).catch(() => router.push("/api/microsoft/login"))
    }

    return (
        <>
            <ResponsiveDialog
                isOpen={isEditOpen}
                setIsOpen={setIsUpdateOpen}
                title="Update recipe"
            >
                <RecipeForm dialogControl={setIsUpdateOpen} refreshRecipeTable={refreshRecipeTable} valueToUpdate={row.original} />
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
                    <DropdownMenuItem onClick={() => setIsUpdateOpen(true)}>Update</DropdownMenuItem>
                    <DropdownMenuItem onClick={() => activityRecipeChange(recipe.recipe_id, !activity)}>{activityButtonText}</DropdownMenuItem>
                </DropdownMenuContent>
            </DropdownMenu>
        </>
    );
}