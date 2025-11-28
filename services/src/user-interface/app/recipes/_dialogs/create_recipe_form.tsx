"use client"

import { zodResolver } from "@hookform/resolvers/zod"
import { useFieldArray, useForm } from "react-hook-form"
import { z } from "zod"

import { Button } from "@/components/ui/button"
import {
    Form,
    FormControl,
    FormField,
    FormItem,
    FormLabel,
    FormMessage,
} from "@/components/ui/form"
import { Calendar } from "@/components/ui/calendar"
import {
    Popover,
    PopoverContent,
    PopoverTrigger,
} from "@/components/ui/popover"
import { Input } from "@/components/ui/input"
import { cn } from "@/lib/utils"
import { format, formatISO } from "date-fns"
import { CalendarIcon } from "lucide-react"
import { useToast } from "@/hooks/use-toast"
import { createRecipe, updateRecipe } from "../_repository/recipe_repository"
import { Recipe } from "../_types/recipe_table_columns"
import { useRouter } from "next/navigation"

export default function RecipeForm({ dialogControl, refreshRecipeTable, valueToUpdate = null }: { dialogControl: Function, refreshRecipeTable: Function, valueToUpdate?: Recipe | null }) {
    const router = useRouter();
    const { toast } = useToast();
    const formSchema = z.object({
        creation_day: z.any(),
        wheat_bran_kg: z.coerce.number().min(0, "Wheat bran cannot be less than 0"),
        rice_bran_kg: z.coerce.number().min(0, "Rice bran cannot be less than 0"),
        beer_yeast_kg: z.coerce.number().min(0, "Beer yeast kgs cannot be less than 0"),
        ddgs_kg: z.coerce.number().min(0, "DDGS kgs cannot be less than 0"),
        insect_feed_kg: z.coerce.number().min(0, "Insect feed kg cannot be less than 0"),
        lignocellulose_kg: z.coerce.number().min(0, "Lignocellulose kgs cannot be less than 0"),
        corn_meal_kg: z.coerce.number().min(0, "Corn meal kgs cannot be less than 0"),
        molasse_kg: z.coerce.number().min(0, "Molasse kgs cannot be less than 0"),
        mcp_kg: z.coerce.number().min(0, "MCP kgs cannot be less than 0"),
        complementary_mineral_feed: z.coerce.number().min(0, "Complementary mineral feed kgs cannot be less than 0"),
        water_l: z.coerce.number().min(0, "Water litres cannot be less than 0"),
        total_amount_mix: z.coerce.number().min(0, "Mix amount kgs cannot be less than 0"),
        ...(valueToUpdate === null && { purpose: z.string().min(1, "Purpose is required") })

    })
    
    type FormValues = z.infer<typeof formSchema>;
    
    var defaultValues = {
        creation_day: new Date(),
        wheat_bran_kg: 0,
        rice_bran_kg: 0,
        beer_yeast_kg: 0,
        ddgs_kg: 0,
        insect_feed_kg: 0,
        lignocellulose_kg: 0,
        corn_meal_kg: 0,
        molasse_kg: 0,
        mcp_kg: 0,
        complementary_mineral_feed: 0,
        water_l: 0,
        total_amount_mix: 0,
        ...(valueToUpdate === null && { purpose: "" })
    }

    if (valueToUpdate !== null) {
        defaultValues = {
            creation_day: valueToUpdate.creation_day,
            wheat_bran_kg: valueToUpdate.wheat_bran_kg,
            rice_bran_kg: valueToUpdate.rice_bran_kg,
            beer_yeast_kg: valueToUpdate.beer_yeast_kg,
            ddgs_kg: valueToUpdate.ddgs_kg,
            insect_feed_kg: valueToUpdate.insect_feed_kg,
            lignocellulose_kg: valueToUpdate.lignocellulose_kg,
            corn_meal_kg: valueToUpdate.corn_meal_kg,
            molasse_kg: valueToUpdate.molasse_kg,
            mcp_kg: valueToUpdate.mcp_kg,
            complementary_mineral_feed: valueToUpdate.complementary_mineral_feed,
            water_l: valueToUpdate.water_l,
            total_amount_mix: valueToUpdate.total_amount_mix,
        }
    }

    const form = useForm<FormValues>({
        resolver: zodResolver(formSchema),
        defaultValues: defaultValues
    })

    async function onSubmit(values: FormValues) {
        const shouldUpdate = valueToUpdate !== null;

        let recipe_body = values
        recipe_body.creation_day = formatISO(recipe_body.creation_day, { representation: 'date' })

        const formData = new FormData()

        formData.append("body", JSON.stringify(values))

        const uploadResult = shouldUpdate ? 
        await updateRecipe(valueToUpdate.recipe_id, formData).catch(() => router.push("/api/microsoft/login")) 
        : 
        await createRecipe(formData).catch(() => router.push("/api/microsoft/login"));

        if (uploadResult == null) {
            toast({
                title: "Error!",
                description: "Unable to create recipe!",
                variant: "error"
            })
            return;
        }

        dialogControl(false)

        toast({
            title: "Success!",
            description: "Created new recipe successfully!",
            variant: "success"
        })

        refreshRecipeTable(0);
    }

    return (
        <Form {...form}>
            <form onSubmit={form.handleSubmit(onSubmit)} className="grid grid-cols-2 gap-x-3 gap-y-5">
                <FormField
                    control={form.control}
                    name="creation_day"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Creation Day</FormLabel>
                            <Popover>
                                <PopoverTrigger asChild>
                                    <FormControl>
                                        <Button
                                            variant={"outline"}
                                            className={cn(
                                                "flex w-full pl-3 text-left font-normal",
                                                !field.value && "text-muted-foreground"
                                            )}
                                        >
                                            {field.value ? (
                                                format(field.value, "PPP")
                                            ) : (
                                                <span>Pick a date</span>
                                            )}
                                            <CalendarIcon className="ml-auto h-4 w-4 opacity-50" />
                                        </Button>
                                    </FormControl>
                                </PopoverTrigger>
                                <PopoverContent className="w-auto p-0" align="start">
                                    <Calendar
                                        mode="single"
                                        onSelect={field.onChange}
                                        selected={field.value}
                                    />
                                </PopoverContent>
                            </Popover>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="wheat_bran_kg"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Wheat bran kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of wheat bran"
                                    value={field.value ?? ""}
                                    onChange={(e) =>
                                        field.onChange(e.target.value === "" ? null : parseFloat(e.target.value))
                                    }
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="rice_bran_kg"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Rice bran kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of rice bran"
                                    value={field.value ?? ""}
                                    onChange={(e) =>
                                        field.onChange(e.target.value === "" ? null : parseFloat(e.target.value))
                                    }
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                                <FormField
                    control={form.control}
                    name="beer_yeast_kg"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Beer yeast kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of wheat bran"
                                    value={field.value ?? ""}
                                    onChange={(e) =>
                                        field.onChange(e.target.value === "" ? null : parseFloat(e.target.value))
                                    }
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="ddgs_kg"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>DDGS kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of ddgs"
                                    value={field.value ?? ""}
                                    onChange={(e) =>
                                        field.onChange(e.target.value === "" ? null : parseFloat(e.target.value))
                                    }
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="insect_feed_kg"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Insect feed kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of insect feed"
                                    value={field.value ?? ""}
                                    onChange={(e) =>
                                        field.onChange(e.target.value === "" ? null : parseFloat(e.target.value))
                                    }
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="lignocellulose_kg"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Lignocellulose kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of lignocellulose"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="corn_meal_kg"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Corn meal kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of corn meal"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="molasse_kg"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Molasse kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of molasse"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="mcp_kg"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>MCP kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of MCP"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="complementary_mineral_feed"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Complementary mineral feed kg</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The kgs of complementary_mineral_feed"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="water_l"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Litres of water</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The litres of watter"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="total_amount_mix"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Total amount of mix</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="Total amount of mix"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                {valueToUpdate === null && (
                    <FormField
                        control={form.control}
                        name="purpose"
                        render={({ field }) => (
                            <FormItem>
                                <FormLabel>Purpose</FormLabel>
                                <FormControl>
                                    <Input {...field} value={field.value as string ?? ""} placeholder="Purpose" />
                                </FormControl>
                                <FormMessage />
                            </FormItem>
                        )}
                    />
                )}

                <Button type="submit" className="col-span-2">Submit</Button>
            </form>
        </Form>
    )
}
