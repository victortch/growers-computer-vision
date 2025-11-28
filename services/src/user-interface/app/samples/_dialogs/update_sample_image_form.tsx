"use client"

import { zodResolver } from "@hookform/resolvers/zod"
import { useForm } from "react-hook-form"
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
import { Input } from "@/components/ui/input"
import { useToast } from "@/hooks/use-toast"
import { SampleImage } from "../_types/image_table_columns"
import { updateImage } from "../_repository/sample_image_repository"
import { useRouter } from "next/navigation"

const updateImageSchema = z.object({
    weight: z.coerce.number().gt(0, "Weight of sample cannot be less than 0")
})


type FormValues = z.infer<typeof updateImageSchema>;

export default function UpdateImageForm({ dialogControl, refreshSampleTable, image }: { dialogControl: Function, refreshSampleTable: Function, image: SampleImage }) {
    const router = useRouter()
    const { toast } = useToast();

    const form = useForm<FormValues>({
        resolver: zodResolver(updateImageSchema),
        defaultValues: {
            weight: image.weight
        }
    })


    async function onSubmit(values: FormValues) {
        const uploadResult = await updateImage(image.id, values).catch(() => router.push("/api/microsoft/login"));

        if (uploadResult == null) {
            toast({
                title: "Error!",
                description: "Unable to create sample!",
                variant: "error"
            })
            return;
        }

        dialogControl(false)

        toast({
            title: "Success!",
            description: "Created new sample successfully!",
            variant: "success"
        })

        refreshSampleTable(0);
    }

    return (
        <Form {...form}>
            <form onSubmit={form.handleSubmit(onSubmit)} className="grid grid-cols-1 gap-x-3 gap-y-5">
                <FormField
                    control={form.control}
                    name="weight"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Weight</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="New weight"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <Button type="submit" className="col-span-2">Submit</Button>
            </form>
        </Form>
    )
}
