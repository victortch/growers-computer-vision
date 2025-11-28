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

import { DataRecipeTable } from "./_tables/recipe_table"
import { useEffect, useState } from "react"
import { getRecipes } from "./_repository/recipe_repository"
import getRecipeTableColumns from "./_types/recipe_table_columns"
import { useToast } from "@/hooks/use-toast"
import CreateRecipeDialog from "./_dialogs/create_recipe_dialog"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { Calendar } from "@/components/ui/calendar"
import { formatISO } from "date-fns"
import { useRouter } from "next/navigation"


export default function Recipes() {
  const router = useRouter()
  const [recipes, setRecipes] = useState([]);
  const [totalRows, setTotalRows] = useState(0);
  const [isLoading, setLoading] = useState(false);
  const [currentPage, setCurrentPage] = useState(0)
  const PAGESIZE = 10;

  function refreshRecipeTable(page: number = 0) {
    if (page < 0) {
      page = currentPage;
    }
    setLoading(true)
    setCurrentPage(page)
      getRecipes(page, PAGESIZE).then((recipes) => {
          setRecipes(recipes.data)
          setTotalRows(recipes.count)
      }).catch(() => router.push('/api/microsoft/login'))
          .finally(() => {
              setLoading(false); // ✅ moved here
          });
  }

  useEffect(() => {
    refreshRecipeTable(0)
  }, [])

  return (
    <main className="flex flex-col items-center justify-center flex-1 place-items-center gap-4 p-4 sm:px-6 sm:py-0 md:gap-8 lg:grid-cols-3 xl:grid-cols-3" >
      <div className="grid auto-rows-max items-start gap-4 md:gap-8 lg:col-span-2">
        <div className="grid gap-4 sm:grid-cols-2 md:grid-cols-4 lg:grid-cols-2 xl:grid-cols-4">
          <Card
            className="sm:col-span-2" x-chunk="dashboard-05-chunk-0"
          >
            <CardHeader className="pb-3">
              <CardTitle>Recent recipes</CardTitle>
              <CardDescription className="max-w-lg text-balance leading-relaxed">
                Recipes represent the ingredients given to the larvaes in the process.
                To create a new recipe click the button below.
              </CardDescription>
            </CardHeader>
            <CardFooter>
              <CreateRecipeDialog refreshRecipeTable={refreshRecipeTable} />
            </CardFooter>
          </Card>
        </div>
        <Tabs defaultValue="week">
          <TabsContent value="week">
            <Card x-chunk="dashboard-05-chunk-3">
              <CardHeader className="px-7">
                <CardTitle>Recipes</CardTitle>
                <CardDescription>
                  Registered recipes.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <DataRecipeTable columns={getRecipeTableColumns(refreshRecipeTable)} data={recipes != null ? recipes : []} fetchData={refreshRecipeTable} totalRows={totalRows} pageSize={PAGESIZE} />
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </main>
  )
}
