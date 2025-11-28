"use client"

import {
  CalendarIcon,
  File,
  X,
} from "lucide-react"

import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

import {
  Tabs,
  TabsContent,
} from "@/components/ui/tabs"
import SamplesCard from "./samples_card"
import { DataTable } from "./_tables/sample_table"
import { useEffect, useState } from "react"
import SampleDashboardData, { downloadExport, getSamples, fetchSampleDashboardData } from "./_repository/sample_repository"
import getColumns, { CrateCategory } from "./_types/sample_table_columns"
import { useToast } from "@/hooks/use-toast"
import CreateSampleDialog from "./_dialogs/create_sample_dialog"
import { SingleItemCard } from "./single_item_card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { Calendar } from "@/components/ui/calendar"
import { formatISO } from "date-fns"
import { useRouter } from "next/navigation"


export default function Samples() {
  const router = useRouter()
  const [samples, setSamples] = useState([]);
  const [totalRows, setTotalRows] = useState(0);
  const [sampleDashboardData, setSampleDashboardData] = useState<SampleDashboardData | null>(null);
  const [isLoading, setLoading] = useState(false);
  const [currentPage, setCurrentPage] = useState(0)
  const [categoryFilter, setCategoryFilter] = useState<string>("")
  const [dateFilter, setDateFilter] = useState<Date>()
  const { toast } = useToast();
  const PAGESIZE = 10;

  function refreshSampleTable(page: number = 0) {
    if (page < 0) {
      page = currentPage;
    }
    setLoading(true)
    setCurrentPage(page)
    getSamples(page, PAGESIZE, categoryFilter, dateFilter).then((samples) => {
      setSamples(samples.data)
      setTotalRows(samples.count)
    }).catch(() => router.push('/api/microsoft/login'))

    fetchSampleDashboardData().then((data) => {
      setSampleDashboardData(data);
    });

    setLoading(false)
  }

  async function downloadCSV() {
    const blob = await downloadExport().catch(() => router.push("/api/microsoft/login"));

    if (!blob) {
      toast({
        title: "Error!",
        description: "Unable to generate file export!",
        variant: "error"
      })
      return;
    }

    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    const now = new Date();
    a.download = `samples-${now.getFullYear()}-${now.getMonth() + 1}.csv`;  // Set the filename
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  }

  useEffect(() => {
    refreshSampleTable(0)
  }, [categoryFilter, dateFilter])

  return (
    <main className="flex flex-col items-center justify-center flex-1 place-items-center gap-4 p-4 sm:px-6 sm:py-0 md:gap-8 lg:grid-cols-3 xl:grid-cols-3" >
      <div className="grid auto-rows-max items-start gap-4 md:gap-8 lg:col-span-2">
        <div className="grid gap-4 sm:grid-cols-2 md:grid-cols-4 lg:grid-cols-2 xl:grid-cols-4">
          <Card
            className="sm:col-span-2" x-chunk="dashboard-05-chunk-0"
          >
            <CardHeader className="pb-3">
              <CardTitle>Recent samples</CardTitle>
              <CardDescription className="max-w-lg text-balance leading-relaxed">
                Samples represent the images taken in
                for an assigned batch of growers. To create a new batch click the button below.
              </CardDescription>
            </CardHeader>
            <CardFooter>
              <CreateSampleDialog refreshSampleTable={refreshSampleTable} />
            </CardFooter>
          </Card>
          <SingleItemCard title={"Today"} value={sampleDashboardData?.today_total.value || 0} description="larvae counted" />
          <SamplesCard larvae_count={sampleDashboardData?.current_month_total.value || 0} percent_increase={sampleDashboardData?.monthly_percent_change_total || 0} period="month" />
        </div>
        <Tabs defaultValue="week">
          <div className="flex items-center">
            <div className="ml-auto flex items-center gap-2">
              <div className="relative w-full max-w-xs">
                <Popover>
                  <PopoverTrigger asChild>
                    <Button variant={"outline"}>
                      <span className="mr-2">{dateFilter ? formatISO(dateFilter, { representation: 'date' }) : "Pick a date"}</span>
                      <CalendarIcon className="h-4 w-4 opacity-50" />
                    </Button>
                  </PopoverTrigger>
                  <PopoverContent className="w-auto p-0" align="start">
                    <Calendar mode="single" onSelect={setDateFilter} selected={dateFilter} />
                  </PopoverContent>
                </Popover>
                {dateFilter && (
                  <button
                    // For some reason default value for calendar is undefined
                    onClick={() => setDateFilter(undefined)}
                    className="absolute -right-1.5 -top-1.5 rounded-sm p-0.5 text-white bg-destructive hover:bg-destructive/120"
                  >
                    <X className="h-3 w-3" />
                  </button>
                )}
              </div>
              <div className="relative w-full max-w-xs">
                <Select value={categoryFilter} onValueChange={(value) => {
                  setCategoryFilter(value);
                }}>
                  <SelectTrigger className="h-9 gap-1 text-sm bg-background font-medium">
                    <SelectValue placeholder="Category" />
                  </SelectTrigger>
                  <SelectContent>
                    {Object.values(CrateCategory).map(category => (
                      <SelectItem className="font-medium cursor-pointer" value={category} key={category}> {category.toUpperCase()}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                {categoryFilter && (
                  <button
                    onClick={() => {
                      setCategoryFilter("");
                    }}
                    className="absolute -right-1.5 -top-1.5 rounded-sm p-0.5 text-white bg-destructive hover:bg-destructive/120"
                  >
                    <X className="h-3 w-3" />
                  </button>
                )}
              </div>
              <Button
                size="sm"
                variant="outline"
                className="h-9 gap-1 text-sm"
              >
                <File className="h-3.5 w-3.5" />
                <span className="sr-only sm:not-sr-only" onClick={downloadCSV}>Export</span>
              </Button>
            </div>
          </div>
          <TabsContent value="week">
            <Card x-chunk="dashboard-05-chunk-3">
              <CardHeader className="px-7">
                <CardTitle>Samples</CardTitle>
                <CardDescription>
                  Recent samples.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <DataTable columns={getColumns(refreshSampleTable)} data={samples != null ? samples : []} fetchData={refreshSampleTable} totalRows={totalRows} pageSize={PAGESIZE} dateFilter={dateFilter} categoryFilter = {categoryFilter}/>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </main>
  )
}
