import { ColumnDef } from "@tanstack/react-table"
import { Badge } from "@/components/ui/badge"
import { SampleImage } from "./image_table_columns"
import { SampleTableRowActions } from "./sample_table_row_actions"

export enum CrateCategory {
  AIRBNB = "airbnb",
  MULTIFLY = "multifly",
  AFTER_SUSPENSION = "after_suspension",
  SELECTED = "selected"
}

export type Sample = {
  id: string
  created_at: Date
  crate_id: string
  valid: boolean
  taken_by: string
  category: CrateCategory
  crate_date: Date
  crate_weight: number
  sample_weight_twenty_larvae: number
  larvae_dm_percent: number
  larvae_moisture_percent:number
  frass_dm_percent: number
  frass_moisture_percent: number
  ph: number
  ai_larvae_count: number
  avg_ai_larvae_count: number
  avg_ai_weight: number
  images: SampleImage[]
}

export default function getSampleTableColumns(refreshSampleTable: Function): ColumnDef<Sample>[] {
  return [
    {
      accessorKey: "created_at",
      header: "Date",
    },
    {
      accessorKey: "crate_id",
      header: "Crate number",
    },
    {
      header: "Author",
      accessorFn: row => `${row.taken_by.split("@")[0]}`
    },
    {
      accessorKey: "crate_date",
      header: "Crate date",
    },
    {
      accessorKey: "crate_weight",
      header: "Crate Weight",
    },
    {
      accessorKey: "larvae_dm_percent",
      header: "Larvae DM (%)",
      cell: ({ getValue }) => {
        const value = getValue<number>();
        const isWarning = value < 23 || value > 40;

        return (
          <span title={isWarning ? "Warning: Value is not within the requested range from 23 to 40" : ""} style={{
            color: isWarning ? '#FBBF24' : 'inherit', fontWeight: isWarning ? 'bold' : 'normal',
            cursor: isWarning ? 'help' : 'default'
          }}>
            {value}
          </span>
        );
      },
    },
    {
      accessorKey: "frass_dm_percent",
      header: "Frass DM (%)",
      cell: ({ getValue }) => {
        const value = getValue<number>();
        const isWarning = value < 30 || value > 70;

        return (
          <span title={isWarning ? "Warning: Value is not within the requested range from 30 to 70" : ""} style={{
            color: isWarning ? '#FBBF24' : 'inherit', fontWeight: isWarning ? 'bold' : 'normal',
            cursor: isWarning ? 'help' : 'default'
          }}>
            {value}
          </span>
        );
      },
    },
    {
      accessorKey: "ph",
      header: "pH",
      cell: ({ getValue }) => {
        const value = getValue<number>();
        const isWarning = value < 4 || value > 9;

        return (
          <span title={isWarning ? "Warning: Value is not within the requested range from 4 to 9" : ""} style={{
            color: isWarning ? '#FBBF24' : 'inherit', fontWeight: isWarning ? 'bold' : 'normal',
            cursor: isWarning ? 'help' : 'default'
          }}>
            {value}
          </span>
        );
      },
    },
    {
      accessorKey: "avg_ai_larvae_count",
      header: "AI Count (AVG)",
      cell: ({ getValue, row }) => {
        const value = getValue<number>();
        const category = (row.original.category as string)?.toUpperCase();
        const isWarning = category !== "AIRBNB" && (value < 0 || value > 132000);

        return (
          <span title={isWarning ? "Warning: Value is not within the requested range from 0 to 132 000" : ""} style={{
            color: isWarning ? '#FBBF24' : 'inherit', fontWeight: isWarning ? 'bold' : 'normal',
            cursor: isWarning ? 'help' : 'default'
          }}>
            {value}
          </span>
        );
      },
    },
    {
      accessorKey: "avg_ai_weight",
      header: "AI Weight (AVG)",
    },
    {
      accessorKey: "category",
      header: "Category",
      cell: (props) => {
        const value = (props.getValue() as string).toUpperCase()

        if (!(value in CrateCategory)) {
          return <></>
        }

        return (
          <Badge variant={"outline"}>{value}</Badge>
        );
      }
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
      cell: ({ row }) => <SampleTableRowActions row={row} refreshSampleTable={refreshSampleTable} />
    }
  ]
} 