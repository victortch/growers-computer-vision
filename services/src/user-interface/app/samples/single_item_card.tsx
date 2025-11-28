import { Card } from "@/components/ui/card";

export function SingleItemCard({
    title,
    value,
    description,
}: {
    title: string;
    value: number
    description?: string;
}) {

    return (
        <Card className="content-center">
            <div className="flex flex-col px-6 py-2 overflow-hidden content-center items-center">
                <div className="flex flex-col items-center space-y-2">
                    <div className="text-lg font-medium text-muted-foreground">{title}</div>
                    <div className="text-6xl font-semi-bold tracking-tight leading-none">{value}</div>
                    <div className="text-lg font-medium text-muted-foreground">{description}</div>
                </div>
            </div>
        </Card>
    );

}