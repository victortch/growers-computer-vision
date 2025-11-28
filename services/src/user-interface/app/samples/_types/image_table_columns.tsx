"use client";

import { Badge } from "@/components/ui/badge";
import { ColumnDef } from "@tanstack/react-table";
import { SampleImageTableRowActions } from "./sample_image_row_actions";

export type SampleImage = {
  id: string;
  original_name: string;
  valid: boolean;
  ai_larvae_count: number;
  weight: number;
  inferred_crate_count: number;
  ai_weight: number;
  larvae_locations: number[][];
};


export type SampleImagesColumn = SampleImage
export default function getSampleImagesColumns(refreshSampleTable: Function, sampleId: string): ColumnDef<SampleImagesColumn>[] {
  return [{
    accessorKey: "original_name",
    header: "Name"
  },
  {
    accessorKey: "weight",
    header: "Weight"
  },
  {
    accessorKey: "ai_larvae_count",
    header: "AI Count"
  },
  {
    accessorKey: "inferred_crate_count",
    header: "Crate Count"
  },
    {
    accessorKey: "ai_weight",
    header: "AI Weight"
  },
  {
    accessorKey: "valid",
    header: "Status",
    cell: (props) => {
      return (
        <Badge variant={props.getValue() === true ? "success" : "destructive"}>{props.getValue() === true ? "OK" : "INVALID"}</Badge>
      );
    }
  },
  {
    id: "actions",
    enableHiding: false,
    cell: ({ row }) => <SampleImageTableRowActions sampleId={sampleId} row={row} refreshSampleTable={refreshSampleTable} />

  }
  ];
}
