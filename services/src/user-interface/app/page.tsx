"use client";

import { Bar, XAxis, YAxis, ComposedChart } from "recharts";
import { CrateCategory } from "./samples/_types/sample_table_columns"

import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  ChartContainer,
  ChartTooltip,
  ChartTooltipContent,
} from "@/components/ui/chart";
import { useEffect, useState } from "react";
import {
  type MetricsReading,
  fetchDashboardData,
  fetchSixMonthsDashboardData,
} from "./dashboard_repository";
import { Calendar } from "@/components/ui/calendar";
import { CalendarIcon, ChevronDownIcon } from "lucide-react";
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover";
import * as React from "react";
import { Button } from "@/components/ui/button";
import { format } from "date-fns";

export default function Dashboard() {
  const [dashboardData, setDashboardData] = useState<MetricsReading[] | null>(
    null
  );


  const [sixMonthsDashboardData, setSixMonthsDashboardData] = useState<MetricsReading[] | null>(
    null
  );


  const [loading, setLoading] = useState(true);
  
  const [selectedWeeklyMetricsDate, setWeeklyMetricsDate] = useState<Date>(
    () => {
      if (typeof window !== "undefined") {
        const savedDate = localStorage.getItem("weeklyMetricsDate");
        return savedDate ? new Date(savedDate) : new Date();
      }
      return new Date();
    }
  );
  const [openWeeklyMetricsCalendar, setOpenWeeklyMetricsCalendar] = useState(false);
  
  
  const [openWeeklyMetricsCategoryPopover, setOpenWeeklyMetricsCategoryPopover] = useState(false);
  const [selectedWeeklyMetricsCategory, setSelectedWeeklyMetricsCategory] = useState<string>(
    () => {
      if (typeof window !== "undefined") {
        return localStorage.getItem("weeklyMetricsCategory") ?? "AIRBNB";
      }
      return "AIRBNB";
    }
  );
  const [selectedSixMonthsMetricsDate, setSixMonthsMetricsDate] = useState<Date>(
    () => {
      if (typeof window !== "undefined") {
        const savedDate = localStorage.getItem("sixMonthsMetricsDate");
        return savedDate ? new Date(savedDate) : new Date();
      }
      return new Date();
    }
  );
  const [openSixMonthsMetricsCalendar, setOpenSixMonthsMetricsCalendar] = useState(false);
  const [openSixMonthsCountCategoryPopover, setOpenSixMonthsCountCategoryPopover] = useState(false);
  const [selectedSixMonthsMetricsCategory, setSelectedSixMonthsMetricsCategory] = useState<string>(
    () => {
      if (typeof window !== "undefined") {
        return localStorage.getItem("sixMonthsMetricsCategory") ?? "AIRBNB";
      }
      return "AIRBNB";
    }
  );


  useEffect(() => {
    if (typeof window !== 'undefined' && selectedWeeklyMetricsDate) {
      localStorage.setItem("weeklyMetricsDate", selectedWeeklyMetricsDate.toISOString());
    }
  }, [selectedWeeklyMetricsDate]);

  useEffect(() => {
    if (typeof window !== 'undefined' && selectedWeeklyMetricsCategory) {
      localStorage.setItem("weeklyMetricsCategory", selectedWeeklyMetricsCategory);
    }
  }, [selectedWeeklyMetricsCategory]);

  useEffect(() => {
    if (typeof window !== 'undefined' && selectedSixMonthsMetricsDate) {
      localStorage.setItem("sixMonthsMetricsDate", selectedSixMonthsMetricsDate.toISOString());
    }
  }, [selectedSixMonthsMetricsDate]);

  useEffect(() => {
    if (typeof window !== 'undefined' && selectedSixMonthsMetricsCategory) {
      localStorage.setItem("sixMonthsMetricsCategory", selectedSixMonthsMetricsCategory);
    }
  }, [selectedSixMonthsMetricsCategory]);


  useEffect(() => {
    setLoading(true);
    const formattedDate = format(selectedWeeklyMetricsDate, "yyyy-MM-dd");
    fetchDashboardData(formattedDate, selectedWeeklyMetricsCategory)
    .then((data) => setDashboardData(data))
    .catch(console.error)
    .finally(() => setLoading(false));
  }, [selectedWeeklyMetricsDate, selectedWeeklyMetricsCategory]);

  useEffect(() => {
    setLoading(true);
    const formattedDate = format(selectedSixMonthsMetricsDate, "yyyy-MM-dd");
    fetchSixMonthsDashboardData(formattedDate, selectedSixMonthsMetricsCategory)
    .then((data) => setSixMonthsDashboardData(data))
    .catch(console.error)
    .finally(() => setLoading(false));
    console.log(sixMonthsDashboardData)
  }, [selectedSixMonthsMetricsDate, selectedSixMonthsMetricsCategory]);

  const handleWeeklyMetricsDateChange = (date: Date) => {
    setWeeklyMetricsDate(date);
    setOpenWeeklyMetricsCalendar(false);
  };

  const handleWeeklyMetricsCategoryChange = (category: string) => {
    setSelectedWeeklyMetricsCategory(category);
    setOpenWeeklyMetricsCategoryPopover(false);
  };

  const handleSixMonthsMetricsDateChange = (date: Date) => {
    setSixMonthsMetricsDate(date);
    setOpenSixMonthsMetricsCalendar(false);
  };

  const handleSixMonthsMetricsCategoryChange = (category: string) => {
    setSelectedSixMonthsMetricsCategory(category);
    setOpenSixMonthsCountCategoryPopover(false);
  };

  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return <div className="chart-wrapper mx-auto p-6">Loading...</div>;
  }

  return (
    <div className="chart-wrapper mx-auto p-6">
       <div className="grid grid-cols-1 gap-6 mb-6">
        <div className="lg:col-span-2">
          {/* First Graph - Weekly */}
          <div className="flex flex-col space-y-2">
            <Card className="h-full w-full">
              <CardHeader className="pb-0 mb-2">
                <CardDescription>Weekly metrics</CardDescription>
                <CardTitle className="text-4xl tabular-nums">
                  {dashboardData
                    ? dashboardData.find(
                      (reading) =>
                        new Date(reading.reading_date).toDateString() ===
                        selectedWeeklyMetricsDate.toDateString()
                    )?.total_value ?? 0
                    : 0}{" "}
                  <span className="font-sans text-sm font-normal tracking-normal text-muted-foreground">
                    larvae today for the selected date
                  </span>
                </CardTitle>
              </CardHeader>

            <CardDescription className="pb-0 mb-2">Choose a date to filter the data.</CardDescription>
            <Popover open={openWeeklyMetricsCalendar} onOpenChange={setOpenWeeklyMetricsCalendar}>
              <PopoverTrigger asChild>
                <Button
                  variant="outline"
                  className="w-full justify-start text-left p-3"
                  onClick={() => setOpenWeeklyMetricsCalendar(true)}
                >
                  <CalendarIcon className="mr-2 h-4 w-4" />
                  {selectedWeeklyMetricsDate
                    ? format(selectedWeeklyMetricsDate, "yyyy-MM-dd")
                    : "Pick a date"}
                </Button>
              </PopoverTrigger>
              <PopoverContent align="end" side="top" className="p-0 z-50">
                <Calendar
                  mode="single"
                  selected={selectedWeeklyMetricsDate || undefined}
                  onSelect={(date) => {
                    if (date) {
                      handleWeeklyMetricsDateChange(date);
                    }
                  }}
                  initialFocus
                />
              </PopoverContent>
            </Popover>
            <CardDescription className="pb-0 mb-2 mt-2">Choose crate category.</CardDescription>
            <Popover open={openWeeklyMetricsCategoryPopover} onOpenChange={setOpenWeeklyMetricsCategoryPopover}>
              <PopoverTrigger asChild>
                <Button
                  variant="outline"
                  className="w-full justify-start text-left p-3"
                  onClick={() => setOpenWeeklyMetricsCategoryPopover(true)}
                >
                  <ChevronDownIcon className="mr-2 h-4 w-4" />
                  {selectedWeeklyMetricsCategory?.toUpperCase() || "Select a category"}
                </Button>
              </PopoverTrigger>
              <PopoverContent align="end" side="bottom" className="p-0 z-50">
                <div className="flex flex-col space-y-1 p-2">
                  {Object.values(CrateCategory).map((category) => (
                    <button
                      key={category.toUpperCase()}
                      onClick={() => {
                        handleWeeklyMetricsCategoryChange(category)
                      }}
                      className="text-left px-3 py-2 rounded hover:bg-accent cursor-pointer"
                    >
                      {category.toUpperCase()}
                    </button>
                  ))}
                </div>
              </PopoverContent>
            </Popover>

              {dashboardData && !loading && (
                <>
                  <CardContent>
                    <ChartContainer
                      config={{
                        reading_date: { label: "Date " },
                        total_value: { label: "Total ", color: "hsl(var(--chart-1))" },
                        avg_frass_value: { label: "Avg MC Frass ", color: "hsl(var(--chart-2))" },
                        avg_ph: { label: "Avg pH ", color: "hsl(var(--chart-3))"},
                        avg_weight_per_larvae: { label: "1 larvae avg (mg) ", color: "hsl(var(--chart-4))"}
                      }}
                    >
                      <ComposedChart
                        data={dashboardData.map((reading) => ({
                          reading_date: reading.reading_date,
                          total_value: reading.total_value ?? 0,
                          avg_frass_value: reading.avg_frass_value ?? 0,
                          avg_ph: reading.avg_ph ?? 0,
                          avg_weight_per_larvae: reading.avg_weight_per_larvae ?? 0,
                        }))}
                        margin={{ left: 20, right: 30, top: 20, bottom: 20 }}
                      >
                        <XAxis
                          dataKey="reading_date"
                          tickLine={false}
                          axisLine={false}
                          tickMargin={8}
                          tickFormatter={(value) =>
                            new Date(value).toLocaleDateString("en-US", { weekday: "short" })
                          }
                        />
                        <YAxis yAxisId="total_value" orientation="left" hide={true} />
                        <YAxis yAxisId="avg_frass_value" orientation="right" hide={true} />
                        <YAxis yAxisId="avg_ph" orientation="left" hide={true} />
                        <YAxis yAxisId="avg_weight_per_larvae" orientation="right" hide={true} />

                        <Bar yAxisId="total_value" dataKey="total_value" fill="hsl(var(--chart-1))" maxBarSize={35} />
                        <Bar yAxisId="avg_frass_value" dataKey="avg_frass_value" fill="hsl(var(--chart-2))" maxBarSize={35} />
                        <Bar yAxisId="avg_ph" dataKey="avg_ph" fill="hsl(var(--chart-3))" maxBarSize={35} />
                        <Bar yAxisId="avg_weight_per_larvae" dataKey="avg_weight_per_larvae" fill="hsl(var(--chart-4))" maxBarSize={35} />
                        <ChartTooltip
                          content={
                            <ChartTooltipContent
                              labelFormatter={(value) =>
                                new Date(value).toLocaleDateString("en-US", {
                                  day: "numeric",
                                  month: "long",
                                })
                              }
                            />
                          }
                          cursor={false}
                        />
                      </ComposedChart>
                    </ChartContainer>
                  </CardContent>

                  <CardFooter className="flex-col items-start gap-1">
                    <CardDescription>
                      Over the last 7 days you collected{" "}
                      <span className="font-medium text-foreground">
                        {dashboardData.reduce((sum, m) => sum + (m.total_value ?? 0), 0)}
                      </span>{" "}
                      larvae{selectedWeeklyMetricsCategory ? ` for ${selectedWeeklyMetricsCategory} category` : ""}
                    </CardDescription>
                  </CardFooter>
                </>
              )}
            </Card>
          </div>


          {/* Second Graph - Last six months */}
          <div className="flex flex-col space-y-2">
            <Card className="h-full w-full">
              <CardHeader className="pb-0 mb-2">
                <CardDescription>Last six months</CardDescription>
                <CardTitle className="text-4xl tabular-nums">
                  {sixMonthsDashboardData
                    ? sixMonthsDashboardData
                      .filter((m) => {
                        const readingDate = new Date(m.reading_date);
                        const selectedMonth = selectedSixMonthsMetricsDate.getMonth();
                        const selectedYear = selectedSixMonthsMetricsDate.getFullYear();

                        // Ensure the month/year match
                        return readingDate.getMonth() === selectedMonth && readingDate.getFullYear() === selectedYear;
                      })
                      .reduce((sum, m) => sum + (m.total_value ?? 0), 0)
                    : 0}{" "}
                  <span className="font-sans text-sm font-normal tracking-normal text-muted-foreground">
                    larvae in the selected month
                  </span>
                </CardTitle>
              </CardHeader>

              <CardDescription className="pb-0 mb-2">Choose a date to filter the data.</CardDescription>
              <Popover open={openSixMonthsMetricsCalendar} onOpenChange={setOpenSixMonthsMetricsCalendar}>
                <PopoverTrigger asChild>
                  <Button
                    variant="outline"
                    className="w-full justify-start text-left p-3"
                    onClick={() => setOpenSixMonthsMetricsCalendar(true)}
                  >
                    <CalendarIcon className="mr-2 h-4 w-4" />
                    {selectedSixMonthsMetricsDate
                      ? format(selectedSixMonthsMetricsDate, "yyyy-MM-dd")
                      : "Pick a date"}
                  </Button>
                </PopoverTrigger>
                <PopoverContent align="end" side="top" className="p-0 z-50">
                  <Calendar
                    mode="single"
                    selected={selectedSixMonthsMetricsDate || undefined}
                    onSelect={(date) => {
                      if (date) {
                        handleSixMonthsMetricsDateChange(date);
                      }
                    }}
                    initialFocus
                  />
                </PopoverContent>
              </Popover>

              <CardDescription className="pb-0 mb-2 mt-2">Choose crate category.</CardDescription>
              <Popover
                open={openSixMonthsCountCategoryPopover}
                onOpenChange={setOpenSixMonthsCountCategoryPopover}
              >
                <PopoverTrigger asChild>
                  <Button
                    variant="outline"
                    className="w-full justify-start text-left p-3"
                    onClick={() => setOpenSixMonthsCountCategoryPopover(true)}
                  >
                    <ChevronDownIcon className="mr-2 h-4 w-4" />
                    {selectedSixMonthsMetricsCategory?.toUpperCase() || "Select a category"}
                  </Button>
                </PopoverTrigger>
                <PopoverContent align="end" side="bottom" className="p-0 z-50">
                  <div className="flex flex-col space-y-1 p-2">
                    {Object.values(CrateCategory).map((category) => (
                      <button
                        key={category.toUpperCase()}
                        onClick={() => {
                          handleSixMonthsMetricsCategoryChange(category);
                        }}
                        className="text-left px-3 py-2 rounded hover:bg-accent cursor-pointer"
                      >
                        {category.toUpperCase()}
                      </button>
                    ))}
                  </div>
                </PopoverContent>
              </Popover>

              {sixMonthsDashboardData && selectedSixMonthsMetricsCategory && (
                <>
                  <CardContent>
                    <ChartContainer
                      config={{
                        reading_date: { label: "Month" },
                        total_value: { label: "Total larvae", color: "hsl(var(--chart-1))" },
                        avg_frass_value: { label: "Avg MC Frass", color: "hsl(var(--chart-2))" },
                        avg_ph: { label: "Avg pH", color: "hsl(var(--chart-3))" },
                        avg_weight_per_larvae: { label: "1 larvae avg (mg)", color: "hsl(var(--chart-4))" },
                      }}
                    >
                      <ComposedChart
                        data={sixMonthsDashboardData.map((reading) => ({
                          reading_date: reading.reading_date,
                          total_value: reading.total_value ?? 0,
                          avg_frass_value: reading.avg_frass_value ?? 0,
                          avg_ph: reading.avg_ph ?? 0,
                          avg_weight_per_larvae: reading.avg_weight_per_larvae ?? 0,
                        }))}
                        margin={{ left: 20, right: 30, top: 20, bottom: 20 }}
                      >
                        <XAxis
                          dataKey="reading_date"
                          tickLine={false}
                          axisLine={false}
                          tickMargin={8}
                          tickFormatter={(value) =>
                            new Date(value).toLocaleDateString("en-US", { month: "short" })
                          }
                        />
                        <YAxis yAxisId="total_value" orientation="left" hide={true} />
                        <YAxis yAxisId="avg_frass_value" orientation="right" hide={true} />
                        <YAxis yAxisId="avg_ph" orientation="left" hide={true} />
                        <YAxis yAxisId="avg_weight_per_larvae" orientation="right" hide={true} />

                        <Bar yAxisId="total_value" dataKey="total_value" fill="hsl(var(--chart-1))" maxBarSize={35} />
                        <Bar yAxisId="avg_frass_value" dataKey="avg_frass_value" fill="hsl(var(--chart-2))" maxBarSize={35} />
                        <Bar yAxisId="avg_ph" dataKey="avg_ph" fill="hsl(var(--chart-3))" maxBarSize={35} />
                        <Bar yAxisId="avg_weight_per_larvae" dataKey="avg_weight_per_larvae" fill="hsl(var(--chart-4))" maxBarSize={35} />

                        <ChartTooltip
                          content={
                            <ChartTooltipContent
                              labelFormatter={(value) =>
                                new Date(value).toLocaleDateString("en-US", { month: "long", year: "numeric" })
                              }
                            />
                          }
                          cursor={false}
                        />
                      </ComposedChart>
                    </ChartContainer>
                  </CardContent>

                  <CardFooter className="flex-col items-start gap-1">
                    <CardDescription>
                      Over the last 6 months you collected{" "}
                      <span className="font-medium text-foreground">
                        {sixMonthsDashboardData.reduce((sum, m) => sum + (m.total_value ?? 0), 0)}
                      </span>{" "}
                      larvae{selectedSixMonthsMetricsCategory ? ` for ${selectedSixMonthsMetricsCategory} category` : ""}.
                    </CardDescription>
                  </CardFooter>
                </>
              )}
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}
