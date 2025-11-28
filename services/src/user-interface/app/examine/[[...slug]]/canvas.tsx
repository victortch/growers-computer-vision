"use client"; // Next.js app router

import React, { useState, useEffect, useRef } from "react";
import * as fabric from "fabric";
import { Sample } from "@/app/samples/_types/sample_table_columns";
import { Button } from "@/components/ui/button";
import { Save, Worm } from "lucide-react";
import { getSampleImageURL, updateImage } from "@/app/samples/_repository/sample_image_repository";
import { useToast } from "@/hooks/use-toast";
import { useRouter } from "next/navigation";

export default function Canvas({ sample, imageId, larvaeLocations, refreshParent }: { sample: Sample, imageId: string, larvaeLocations: number[][], refreshParent: Function }) {
    const router = useRouter()
    const [canvas, setCanvas] = useState<fabric.Canvas>();
    const deleteSVG = 'data:image/svg+xml;base64,PD94bWwgdmVyc2lvbj0iMS4wIiA/PjxzdmcgaWQ9IkxheWVyXzEiIHN0eWxlPSJlbmFibGUtYmFja2dyb3VuZDpuZXcgMCAwIDYxMiA3OTI7IiB2ZXJzaW9uPSIxLjEiIHZpZXdCb3g9IjAgMCA2MTIgNzkyIiB4bWw6c3BhY2U9InByZXNlcnZlIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHhtbG5zOnhsaW5rPSJodHRwOi8vd3d3LnczLm9yZy8xOTk5L3hsaW5rIj48c3R5bGUgdHlwZT0idGV4dC9jc3MiPgoJLnN0MHtmaWxsOiNFNDQwNjE7fQo8L3N0eWxlPjxnPjxwYXRoIGNsYXNzPSJzdDAiIGQ9Ik01NjIsMzk2YzAtMTQxLjQtMTE0LjYtMjU2LTI1Ni0yNTZTNTAsMjU0LjYsNTAsMzk2czExNC42LDI1NiwyNTYsMjU2UzU2Miw1MzcuNCw1NjIsMzk2TDU2MiwzOTZ6IE0zNTYuOCwzOTYgICBMNDc1LDUxNC4yTDQyNC4yLDU2NUwzMDYsNDQ2LjhMMTg3LjgsNTY1TDEzNyw1MTQuMkwyNTUuMiwzOTZMMTM3LDI3Ny44bDUwLjgtNTAuOEwzMDYsMzQ1LjJMNDI0LjIsMjI3bDUwLjgsNTAuOEwzNTYuOCwzOTYgICBMMzU2LjgsMzk2eiIvPjwvZz48L3N2Zz4='
    const [deleteIcon, setDeleteIcon] = useState<HTMLImageElement>()
    const containerRef = useRef<HTMLDivElement>(null);
    const [scale, setScale] = useState(0);
    const [canvasImage, setCanvasImage] = useState<fabric.FabricImage>()
    const { toast } = useToast();


    const svgToImage = (svgImage: string) => {
        const image = new Image();
        image.src = svgImage
        return image
    };

    function getScaleValue(img: fabric.FabricImage) {
        if (!containerRef.current) {
            return 1
        }

        const { clientWidth, clientHeight } = containerRef.current;
        const imgWidth = img.width!;
        const imgHeight = img.height!;

        // Determine scaling based on both width and height
        const scaleX = clientWidth / imgWidth;
        const scaleY = clientHeight / imgHeight;

        // Use the smaller scale to ensure the image fits within the container
        var scale = Math.min(scaleX, scaleY) || 1;

        return scale
    }

    function createNewRect(x: number, y: number, width: number, height: number, color: string) {
        const rect = new fabric.Rect({
            height: height,
            width: width,
            stroke: color,
            strokeWidth: 2,
            fill: "transparent",
            hasControls: true,
            strokeUniform: true,
            left: x,
            top: y,
            lockRotation: true,
            cornerColor: color
        });
        rect.controls.mtr.visible = false;

        rect.controls.deleteControl = new fabric.Control({
            x: 0.75, // Position relative to the object
            y: -0.5,
            cursorStyle: "pointer",
            mouseUpHandler: (eventData, transform) => {
                const target = transform.target;
                canvas?.remove(target);
                canvas?.requestRenderAll();
            },
            render: (ctx, left, top, styleOverride, fabricObject) => {
                if (deleteIcon)
                    ctx.drawImage(deleteIcon, left - 10, top - 10, 20, 20); // Adjust size and position

            },
        });

        return rect
    }


    useEffect(() => {
        // Initial load of the image to be populated in the canvas
        setDeleteIcon(svgToImage(deleteSVG))
        fabric.FabricImage.fromURL(getSampleImageURL(sample.id, imageId)).then((img) => {
            if (!containerRef.current || !img || !img.width || !img.height) {
                console.error("Image failed to load or container is missing.");
                return;
            }

            setScale(getScaleValue(img))
            setCanvasImage(img)
        }).catch(() => router.push("/api/microsoft/login"));
    }, [sample, imageId, larvaeLocations]);

    useEffect(() => {
        // Once image is loaded, create a canvas and resize it appropriately to parent container. Then add bounding boxes
        if (canvasImage && containerRef.current) {
            const imgWidth = canvasImage.width!;
            const imgHeight = canvasImage.height!;

            canvasImage.set({
                scaleX: scale,
                scaleY: scale,
                left: 0,
                top: 0,
            });

            const newCanvas = new fabric.Canvas("canvas", {
                width: imgWidth * scale,
                height: imgHeight * scale,
                backgroundImage: canvasImage
            });

            newCanvas.renderAll()
            setCanvas(newCanvas)

            return () => {
                newCanvas.dispose()
            }


        }
    }, [canvasImage]
    )


    useEffect(() => {
        // Once canvas is created, add bounding boxes to the canvas
        if (!canvas) {
            return
        }

        if (larvaeLocations) {
            const scaledLocations = larvaeLocations.map((locationArray: number[]) => locationArray.map((value: number) => value * scale))

            scaledLocations.forEach(bboxCoords => {
                const [startX, startY, endX, endY] = bboxCoords
                const width = endX - startX
                const height = endY - startY

                const newRect = createNewRect(startX, startY, width, height, "lightblue")

                canvas.add(newRect)
            });
        }
        canvas.requestRenderAll()
    }, [canvas]
    )


    const saveNewCoordinates = async (canvas?: fabric.Canvas) => {
        if (!canvas) {
            console.error("Canvas is not initialized.");
            return;
        }

        const bboxes = canvas.getObjects();

        if (!bboxes) {
            console.error("No bboxes found on the canvas.");
            return;
        }

        const resultBboxes: number[][] = []

        bboxes.forEach(bbox => {
            // Get the rectangle's position and dimensions relative to the canvas
            const x = Math.round(bbox.left / scale) || 0;
            const y = Math.round(bbox.top / scale) || 0;
            const width = Math.round(bbox.width * bbox.scaleX / scale) || 0;
            const height = Math.round(bbox.height * bbox.scaleY / scale) || 0;

            resultBboxes.push([x, y, x + width, y + height])
        })

        const res = await updateImage(imageId, { "larvae_locations": resultBboxes })
            .catch(() => router.push("/api/microsoft/login"))

        toast({
            title: res ? "Success" : "Error!",
            description: res ? "Successfuly stored new bounding boxes!" : "Error storing bounding boxes!",
            variant: res ? "success" : "error"
        })

        await refreshParent()
        return resultBboxes
    };

    const addRect = (canvas?: fabric.Canvas) => {
        const newRect = createNewRect(0, 0, 100, 100, "red")
        canvas?.add(newRect);
        canvas?.requestRenderAll();
    };

    return (
        <><div className="grid md:grid-cols-[8%_92%] grid-cols-1 w-full h-full gap-4">
            <div>
                <Button className="w-full mb-3 gap-2" onClick={() => addRect(canvas)}><Worm className="min-w-[16px] w-6 h-6" /></Button>
                <Button className="w-full gap-2" onClick={() => saveNewCoordinates(canvas)}><Save className="min-w-[16px] w-6 h-6" /></Button>
            </div>
            <div ref={containerRef} className="grid w-4/5 h-full justify-start items-start overflow-auto">
                <canvas id="canvas" />
            </div>
        </div>

        </>
    );
}
