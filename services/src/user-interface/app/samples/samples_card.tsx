import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";

export default function SamplesCard({ larvae_count, percent_increase, period }: { larvae_count: number, percent_increase: number, period: string }) {
  var aria_label = `${percent_increase}% increase`

  return (
    <Card x-chunk="dashboard-05-chunk-2">
      <CardHeader className="pb-2">
        <CardDescription>This {period}</CardDescription>
        <CardTitle className="text-4xl">{larvae_count} larvae</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="text-xs text-muted-foreground">
          {percent_increase}% from last {period}
        </div>
      </CardContent>
      <CardFooter>
        <Progress value={percent_increase <= 100 ? percent_increase : 100} aria-label={aria_label} />
      </CardFooter>
    </Card>
  )
}

