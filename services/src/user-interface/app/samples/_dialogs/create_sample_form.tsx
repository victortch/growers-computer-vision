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
import { createSample, updateSample } from "../_repository/sample_repository"
import { DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Separator } from "@/components/ui/separator"
import { Sample, CrateCategory } from "../_types/sample_table_columns"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { useRouter } from "next/navigation"
import { useState, useEffect } from "react"

const formSchema = z.object({
    crate_id: z.string().min(2, { message: "Crate id must be at least 3 symbols" }),
    // taken_by: z.string().min(5, { message: "Name of employee must be at least 5 symbols" }).email("Invalid email address"),
    crate_date: z.any(),
    category: z.string(),
    crate_weight: z.preprocess(
    (val) => (val === "" || val === undefined || val === null ? 0 : val),
    z.coerce.number().gt(0, "Crate weight cannot be less than 0")
    ),
    sample_weight_twenty_larvae: z.preprocess(
    (val) => (val === "" || val === undefined || val === null ? 0 : val),
    z.coerce.number()
    ),
    larvae_moisture_percent: z.preprocess(
    (val) => (val === "" || val === undefined || val === null ? 0 : val),
    z.coerce.number()
    ),
    frass_moisture_percent: z.preprocess(
    (val) => (val === "" || val === undefined || val === null ? 0 : val),
    z.coerce.number()
    ),
    ph: z.preprocess(
    (val) => (val === "" || val === undefined || val === null ? 0 : val),
    z.coerce.number().min(0).max(14)
    ),
    images: z
        .array(
            z.object({
                file: z.any(),
                name: z.string().min(1, { message: "Name is required" }),
                weight: z.coerce.number().gt(0, "Weight of sample cannot be less than 0"),
            })
        )

})


type FormValues = z.infer<typeof formSchema>;

type ImageItem = {
    file: any;
    name: string;
    weight: number;
};

export type ModifiedForm = {
    crate_id: string;
    crate_date: Date;
    crate_weight?: number;
    category?: CrateCategory;
    sample_weight_twenty_larvae?: number;
    larvae_moisture_percent?: number;
    frass_moisture_percent?: number;
    ph?: number;
    images: ImageItem[];
}


export default function SampleForm({ dialogControl, refreshSampleTable, valueToUpdate = null }: { dialogControl: Function, refreshSampleTable: Function, valueToUpdate?: Sample | null }) {
    const router = useRouter();
    const { toast } = useToast();
    var defaultValues: ModifiedForm = {
        crate_id: "",
        crate_date: new Date(),
        crate_weight: undefined,
        category: CrateCategory.AIRBNB,
        sample_weight_twenty_larvae: undefined,
        larvae_moisture_percent: undefined,
        frass_moisture_percent: undefined,
        ph: undefined,
        images: []
    }

    if (valueToUpdate !== null) {
        defaultValues = {
            crate_id: valueToUpdate.crate_id,
            crate_date: valueToUpdate.crate_date,
            crate_weight: valueToUpdate.crate_weight,
            category: valueToUpdate.category,
            sample_weight_twenty_larvae: valueToUpdate.sample_weight_twenty_larvae,
            larvae_moisture_percent: valueToUpdate.larvae_moisture_percent,
            frass_moisture_percent: valueToUpdate.frass_moisture_percent,
            ph: valueToUpdate.ph,
            images: []
        }
    }

    const form = useForm<FormValues>({
        resolver: zodResolver(formSchema),
        defaultValues: defaultValues
    })

    const [phWarning, setPhWarning] = useState<string | null>(null);
    const phValue = form.watch("ph");

    const [larvaeMoistureWarning, setLarvaeMoistureWarning] = useState<string | null>(null);
    const larvaeMoistureValue = form.watch("larvae_moisture_percent");

    const [frassMoistureWarning, setFrassMoistureWarning] = useState<string | null>(null);
    const frassMoistureValue = form.watch("frass_moisture_percent");

    useEffect(() => {
        if (larvaeMoistureValue !== undefined && (larvaeMoistureValue < 60 || larvaeMoistureValue > 80)) {
            setLarvaeMoistureWarning("⚠️ Larvae moisture percentage should be between 60 and 80");
        } else {
            setLarvaeMoistureWarning(null);
        }
    }, [larvaeMoistureValue]);

    useEffect(() => {
        if (frassMoistureValue !== undefined && (frassMoistureValue < 30 || frassMoistureValue > 70)) {
            setFrassMoistureWarning("⚠️ Frass moisture percentage should be between 30 and 70");
        } else {
            setFrassMoistureWarning(null);
        }
    }, [frassMoistureValue]);

    useEffect(() => {
        if (phValue !== undefined && (phValue < 4 || phValue > 9)) {
            setPhWarning("⚠️ pH should be between 4 and 9");
        } else {
            setPhWarning(null);
        }
    }, [phValue]);

    const { fields, append, remove } = useFieldArray({
        name: "images",
        control: form.control,
    });


    async function onSubmit(values: FormValues) {
        const shouldUpdate = valueToUpdate !== null;
        const images = values.images

        const normalized = {
            ...values,
            ph: values.ph ?? 0,
            larvae_moisture_percent: values.larvae_moisture_percent ?? 0,
            frass_moisture_percent: values.frass_moisture_percent ?? 0,
            sample_weight_twenty_larvae: values.sample_weight_twenty_larvae ?? 0,
        };
        let sample_body = normalized
        sample_body.crate_date = formatISO(sample_body.crate_date, { representation: 'date' })

        const formData = new FormData()

        for (let i = 0; i < images.length; i++) {
            formData.append("files", images[i].file)
            delete images[i].file
        }

        formData.append("body", JSON.stringify(normalized))

        const uploadResult = shouldUpdate ?
        await updateSample(valueToUpdate.id, formData).catch(() => router.push("/api/microsoft/login"))
        :
        await createSample(formData).catch(() => router.push("/api/microsoft/login"));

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
            <form onSubmit={form.handleSubmit(onSubmit)} className="grid grid-cols-2 gap-x-3 gap-y-5">
                <FormField
                    control={form.control}
                    name="crate_id"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Crate ID</FormLabel>
                            <FormControl>
                                <Input
                                    type="text"
                                    placeholder="The id of the crate"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                {/* <FormField
                    control={form.control}
                    name="taken_by"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Taken by</FormLabel>
                            <FormControl>
                                <Input
                                    type="text"
                                    placeholder="Employee that took the sample"
                                    {...field}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                /> */}
                <FormField
                    control={form.control}
                    name="crate_date"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Crate date</FormLabel>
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
                    name="crate_weight"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Crate weight</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The weight of the crate"
                                    value={field.value ?? ""}
                                    onChange={(e) => field.onChange(e.target.value === "" ? undefined : Number(e.target.value))}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="category"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Crate category</FormLabel>
                            <Select onValueChange={field.onChange} defaultValue={field.value}>
                                <FormControl>
                                    <SelectTrigger>
                                        <SelectValue placeholder="Select a category" />
                                    </SelectTrigger>
                                </FormControl>
                                <SelectContent>
                                    {Object.values(CrateCategory).map(category => (
                                        <SelectItem value={category} key={category}> {category.toUpperCase()}</SelectItem>
                                    ))}
                                </SelectContent>
                            </Select>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="sample_weight_twenty_larvae"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>20 larvae weight</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The weight of 20 larvae"
                                    value={field.value ?? ""}
                                    onChange={(e) => field.onChange(e.target.value === "" ? undefined : Number(e.target.value))}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="larvae_moisture_percent"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Larvae Moisture (%)</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The larvae dry matter in percent "
                                    value={field.value ?? ""}
                                    onChange={(e) => field.onChange(e.target.value === "" ? undefined : Number(e.target.value))}
                                />
                            </FormControl>
                            <FormMessage />
                            {larvaeMoistureWarning && (
                                <p className="text-yellow-500 text-sm mt-1">{larvaeMoistureWarning}</p>)}

                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="frass_moisture_percent"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>Frass Moisture (%)</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    placeholder="The frass dry matter in percent"
                                    value={field.value ?? ""}
                                    onChange={(e) => field.onChange(e.target.value === "" ? undefined : Number(e.target.value))}
                                />
                            </FormControl>
                            <FormMessage />
                            {frassMoistureWarning && (
                                <p className="text-yellow-500 text-sm mt-1">{frassMoistureWarning}</p>)}

                        </FormItem>
                    )}
                />
                <FormField
                    control={form.control}
                    name="ph"
                    render={({ field }) => (
                        <FormItem>
                            <FormLabel>pH</FormLabel>
                            <FormControl>
                                <Input
                                    type="number"
                                    step="any"
                                    placeholder="Ph"
                                    value={field.value ?? ""}
                                    onChange={(e) => field.onChange(e.target.value === "" ? undefined : Number(e.target.value))}
                                />
                            </FormControl>
                            <FormMessage />
                            {phWarning && (
                                <p className="text-yellow-500 text-sm mt-1">{phWarning}</p>)}
                        </FormItem>
                    )}
                />
                <Separator className="col-span-2" />
                <DialogHeader className="col-span-2">
                    <DialogTitle>Add samples</DialogTitle>
                    <DialogDescription>
                        Add sample images and assign their weight.
                    </DialogDescription>
                </DialogHeader>
                <FormField
                    control={form.control}
                    name="images"
                    render={({ field }) => (
                        <FormItem className="col-span-2">
                            <FormLabel>Images</FormLabel>
                            <FormControl>
                                <Input
                                    type="file"
                                    placeholder="shadcn"
                                    multiple
                                    onChange={(event) => {
                                        event.preventDefault()

                                        if (event.target.files) {
                                            Array.from(event.target.files).map((file) => {
                                                return append({
                                                    file: file,
                                                    name: file.name,
                                                    weight: 0,
                                                });
                                            })
                                        }
                                    }}
                                />
                            </FormControl>
                            <FormMessage />
                        </FormItem>
                    )}
                />
                <div className="grid grid-cols-2 gap-x-3 gap-y-5 col-span-2">
                    {fields.map((field, index) => {
                        return (
                            <div key={field.id} className="grid grid-cols-[3fr,auto] gap-2 items-center">
                                <div>
                                    <FormField
                                        control={form.control}
                                        key={`weight-${field.id}`}
                                        name={`images.${index}.weight`}
                                        render={({ field }) => {
                                            return (
                                                <FormItem>
                                                    <FormLabel>[Weight] {form.getValues(`images.${index}.file.name`)}</FormLabel>
                                                    <FormControl>
                                                        <Input {...field} />
                                                    </FormControl>
                                                    <FormMessage />
                                                </FormItem>
                                            )
                                        }}
                                    />
                                </div>
                                <Button className="place-self-end bg-red-700 hover:bg-red-800" onClick={() => remove(index)}> X </Button>
                            </div>
                        );
                    })}
                </div>
                <Button type="submit" className="col-span-2">Submit</Button>
            </form>
        </Form>
    )
}
