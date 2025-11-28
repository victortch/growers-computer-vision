"use client"

import {
  Settings,
} from "lucide-react"

import { Button } from "@/components/ui/button"
import {
  Drawer,
  DrawerContent,
  DrawerDescription,
  DrawerHeader,
  DrawerTitle,
  DrawerTrigger,
} from "@/components/ui/drawer"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

import { getSample } from "@/app/samples/_repository/sample_repository"
import { useEffect, useState } from "react"
import { Sample } from "@/app/samples/_types/sample_table_columns"
import { SampleImage } from "@/app/samples/_types/image_table_columns"
import Canvas from "./canvas"
import { Badge } from "@/components/ui/badge"
import { useRouter } from "next/navigation"

export default function Examine({ params }: { params: Promise<{ slug?: string[] }> }) {
  const router = useRouter()
  const [sample, setSample] = useState<Sample | null>(null);
  const [sampleImages, setSampleImages] = useState<Map<string, SampleImage>>()
  const [isLoading, setLoading] = useState(false);
  const [currentSampleImageId, setCurrentSampleImageId] = useState<string>();
  const [refreshTrigger, setRefreshTrigger] = useState<boolean>(false)

  async function loadSample() {
    setLoading(true)
    const routeParams = (await params).slug || [null, null]
    const currentSampleId = routeParams[0]
    const currentImageId = currentSampleImageId || routeParams[1]

    if (currentSampleId == null) {
      setLoading(false);
      return
    }

    getSample(currentSampleId).then((response_sample) => {
      if (!response_sample) {
        return
      }

      const map: Map<string, SampleImage> = new Map(response_sample.images.map((image: SampleImage) => [image.id, image]));
      setSampleImages(map)
      setSample(response_sample)

      if (currentImageId) {
        setCurrentSampleImageId(currentImageId);
      }
    }).catch(() => router.push("/api/microsoft/login"));



    setLoading(false)
  }

  async function refresh() {
    setRefreshTrigger(!refreshTrigger)
  }

  useEffect(() => {
    loadSample()
  }, [refreshTrigger])

  return (
    sample && isLoading ? <></> :
      <div className="grid h-screen w-full pl-[56px]">
        <div className="flex flex-col">
          <header className="sticky top-0 z-10 flex h-[57px] items-center gap-1 border-b bg-background px-4">
            <h1 className="text-xl font-semibold">{sample?.crate_id}</h1>
            <Drawer>
              <DrawerTrigger asChild>
                <Button variant="ghost" size="icon" className="md:hidden">
                  <Settings className="size-4" />
                  <span className="sr-only">Crate settings</span>
                </Button>
              </DrawerTrigger>
              <DrawerContent className="max-h-[80vh]">
                <DrawerHeader>
                  <DrawerTitle>Configuration</DrawerTitle>
                  <DrawerDescription>
                    Configure the settings for the batch id and images.
                  </DrawerDescription>
                </DrawerHeader>
                <form className="grid w-full items-start gap-6 overflow-auto p-4 pt-0">
                  <fieldset className="grid gap-6 rounded-lg border p-4">
                    <legend className="-ml-1 px-1 text-sm font-medium">
                      Crate
                    </legend>
                    <div className="grid gap-3">
                      <Label htmlFor="batchId">Crate ID</Label>
                      <p>{sample?.crate_id}</p>
                    </div>
                    <div className="grid gap-3">
                      <Label htmlFor="crateDate">Crate date</Label>
                      <p>{sample?.crate_date.toString()}</p>
                    </div>
                    <div className="grid gap-3">
                      <Label htmlFor="created">Created date</Label>
                      <p>{sample?.created_at.toString()}</p>
                    </div>
                    <div className="grid gap-3">
                      <Label htmlFor="category">Crate category</Label>
                      <Badge variant="outline">{sample?.category.toUpperCase()}</Badge>
                    </div>
                    <Select value={currentSampleImageId} onValueChange={(value) => {
                      if (value && value != "") {
                        setCurrentSampleImageId(value)
                      }
                    }}>
                      <Label htmlFor="imageName">Image name</Label>
                      <SelectTrigger
                        id="sampleName"
                        className="items-start [&_[data-description]]:hidden"
                      >
                        <SelectValue placeholder="Select image" />
                      </SelectTrigger>
                      <SelectContent>
                        {sample ? sample.images.map((image) => {
                          return (<SelectItem value={image.id} key={image.id}>
                            <div className="flex items-start gap-3 text-muted-foreground">
                              <div className="image1">
                                <p>
                                  {image.original_name}
                                </p>
                                <p className="text-xs" data-description>
                                  AI Count: {image.ai_larvae_count} | {image.valid ? "OK" : "INVALID"}
                                </p>
                              </div>
                            </div>
                          </SelectItem>)
                        }) : <></>}
                      </SelectContent>
                    </Select>
                    <div className="grid gap-3">
                      <Label htmlFor="larvaeCount">Count</Label>
                      <Input id="larvaeCount" type="number" disabled value={currentSampleImageId && sampleImages ? sampleImages.get(currentSampleImageId)?.ai_larvae_count?.toString() : ""} />
                    </div>
                    <div className="grid gap-3">
                      <Label htmlFor="sampleWeight">Weight</Label>
                      <Input id="sampleWeight" type="number" disabled placeholder={currentSampleImageId && sampleImages ? sampleImages.get(currentSampleImageId)?.weight?.toString() : ""} />
                    </div>
                    <div className="grid gap-3">
                      <Label htmlFor="inferredCrateWeight">Inferred crate count</Label>
                      <Input id="inferredCrateWeight" type="number" disabled placeholder={currentSampleImageId && sampleImages ? sampleImages.get(currentSampleImageId)?.inferred_crate_count?.toString() : ""} />
                    </div>
                  </fieldset>
                </form>
              </DrawerContent>
            </Drawer>
          </header>
          <main className="grid flex-1 gap-4 overflow-auto p-4 md:grid-cols-2 lg:grid-cols-3">
            <div
              className="relative hidden flex-col items-start gap-8 md:flex" x-chunk="dashboard-03-chunk-0"
            >
              <form className="grid w-full items-start gap-6">
                <fieldset className="grid gap-6 rounded-lg border p-4">
                  <legend className="-ml-1 px-1 text-sm font-medium">
                    Crate
                  </legend>
                  <div className="grid gap-3">
                    <Label htmlFor="batchId">Crate ID</Label>
                    <p>{sample?.crate_id}</p>
                  </div>
                  <div className="grid gap-3">
                    <Label htmlFor="crateDate">Crate date</Label>
                    <p>{sample?.crate_date.toString()}</p>
                  </div>
                  <div className="grid gap-3">
                    <Label htmlFor="created">Created date</Label>
                    <p>{sample?.created_at.toString()}</p>
                  </div>
                  <div className="grid gap-3">
                    <Label htmlFor="category">Crate category</Label>
                    <Badge variant="outline">{sample?.category.toUpperCase()}</Badge>
                  </div>
                  <div className="grid gap-3">
                    <Label htmlFor="sampleName">Sample name</Label>
                    <Select value={currentSampleImageId} onValueChange={(value) => {
                      if (value && value != "") {
                        setCurrentSampleImageId(value)
                      }
                    }}>
                      <SelectTrigger
                        id="sampleName"
                        className="items-start [&_[data-description]]:hidden"
                      >
                        <SelectValue placeholder="Select image" />
                      </SelectTrigger>
                      <SelectContent>
                        {sample ? sample.images.map((image) => {
                          return (<SelectItem value={image.id} key={image.id}>
                            <div className="flex items-start gap-3 text-muted-foreground">
                              <div className="image1">
                                <p>
                                  {image.original_name}
                                </p>
                                <p className="text-xs" data-description>
                                  AI Count: {image.ai_larvae_count} | {image.valid ? "OK" : "INVALID"}
                                </p>
                              </div>
                            </div>
                          </SelectItem>)
                        }) : <></>}
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="grid gap-3">
                    <Label htmlFor="larvaeCount">Larvae Count</Label>
                    <Input id="larvaeCount" type="number" disabled placeholder={currentSampleImageId && sampleImages ? sampleImages.get(currentSampleImageId)?.ai_larvae_count?.toString() : ""} />
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="grid gap-3">
                      <Label htmlFor="sampleWeight">Sample Weight</Label>
                      <Input id="sampleWeight" type="number" disabled placeholder={currentSampleImageId && sampleImages ? sampleImages.get(currentSampleImageId)?.weight?.toString() : ""} />
                    </div>
                    <div className="grid gap-3">
                      <Label htmlFor="inferredCrateWeight">Inferred Crate Count</Label>
                      <Input id="inferredCrateWeight" type="number" disabled placeholder={currentSampleImageId && sampleImages ? sampleImages.get(currentSampleImageId)?.inferred_crate_count?.toString() : ""} />
                    </div>
                  </div>
                </fieldset>

              </form>
            </div>
            <div className="relative flex h-full min-h-[50vh] flex-col rounded-xl bg-muted/50 p-4 lg:col-span-2">
              <div className="flex h-[85%] w-[85%] relative flex-col rounded-xl bg-muted/50 p-4 lg:col-span-2 justify-center items-center">
                {sample && sampleImages && currentSampleImageId && !isLoading ? <Canvas sample={sample} larvaeLocations={sampleImages?.get(currentSampleImageId)?.larvae_locations || []} imageId={currentSampleImageId}
                  refreshParent={refresh}></Canvas> : <></>}

              </div>
            </div>
          </main>
        </div>

      </div>
  )
}