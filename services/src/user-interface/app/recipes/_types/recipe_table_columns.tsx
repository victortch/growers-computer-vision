import { ColumnDef } from "@tanstack/react-table"
import { Badge } from "@/components/ui/badge"
import { RecipeTableRowActions } from "./recipe_table_row_actions"

export type Recipe = {
  recipe_id: string
  creation_day: Date
  wheat_bran_kg: number
  rice_bran_kg: number
  beer_yeast_kg: number
  ddgs_kg: number
  insect_feed_kg: number
  lignocellulose_kg: number
  corn_meal_kg: number
  molasse_kg: number
  mcp_kg: number
  complementary_mineral_feed: number
  water_l: number
  total_amount_mix: number
  variation_nb: number
  purpose: string
  active: boolean
  created_from: string
}

export default function getRecipeTableColumns(refreshRecipeTable: Function): ColumnDef<Recipe>[] {
  return [
    {
      accessorKey: "creation_day",
      header: "Creation Date",
    },
    {
      accessorKey: "wheat_bran_kg",
      header: "Wheat bran",
    },
    {
      accessorKey: "beer_yeast_kg",
      header: "Beer yeast",
    },
    {
      accessorKey: "rice_bran_kg",
      header: "Rice bran",
    },
    {
      accessorKey: "ddgs_kg",
      header: "DDGS",
    },
    {
      accessorKey: "insect_feed_kg",
      header: "Insect feed",
    },
    {
      accessorKey: "lignocellulose_kg",
      header: "Lignocellulose",
    },
    {
      accessorKey: "corn_meal_kg",
      header: "Corn",
    },
    {
      accessorKey: "molasse_kg",
      header: "Molasse",
    },
    {
      accessorKey: "mcp_kg",
      header: "MCP",
    },
    {
      accessorKey: "complementary_mineral_feed",
      header: "Mineral feed",
    },
    {
      accessorKey: "water_l",
      header: "Water",
    },
    {
      accessorKey: "total_amount_mix",
      header: "Mix amount",
    },
    {
      accessorKey: "variation_nb",
      header: "Variation",
    },
    {
      accessorKey: "purpose",
      header: "Purpose",
    },
    {
        accessorKey: "created_from",
        header: "Created from"
    },
    {
      accessorKey: "active",
      header: "Active/Inactive",
      cell: (props) => {
        return (
          <Badge variant={props.getValue() === true ? "success" : "destructive"}>{props.getValue() === true ? "Active" : "Inactive"}</Badge>
        );
      }
    },

    {
      id: "actions",
      enableHiding: false,
      cell: ({ row }) => <RecipeTableRowActions row={row} refreshRecipeTable={refreshRecipeTable} />
    }
  ]
} 