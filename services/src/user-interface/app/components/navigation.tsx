"use client"

import {
    Tooltip,
    TooltipContent,
    TooltipTrigger,
} from "@/components/ui/tooltip"

import { Bug, ChartColumnIncreasing, Pipette, Notebook } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import ModeToggle from "./themeswitch";
import { NavUser } from "./nav_user";
import { useContext } from "react";
import { AuthContext } from "../auth_context";

export default function Navigation() {
    const currentPath = usePathname();
    const authInfo = useContext(AuthContext)

    const inactiveStyle = "group flex h-9 w-9 items-center justify-center rounded-lg text-foreground transition-colors hover:text-primary md:h-8 md:w-8"
    const activeStyle = "group flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-primary-foreground transition-colors hover:text-foreground md:h-8 md:w-8"

    return (<aside className="fixed inset-y-0 left-0 z-10 hidden w-14 flex-col border-r bg-background sm:flex">
        <nav className="flex flex-col items-center gap-4 px-2 sm:py-5">
            <Link
                href="/"
                className="group flex h-9 w-9 shrink-0 items-center justify-center gap-2 rounded-full text-lg font-semibold text-primary md:h-8 md:w-8 md:text-base"
            >
                <Bug className="h-9 w-9 transition-all group-hover:scale-110" />
                <span className="sr-only">Nasekomo</span>
            </Link>
            <Tooltip>
                <TooltipTrigger asChild>
                    <Link
                        href="/"
                        className={currentPath === "/" ? activeStyle : inactiveStyle}
                    >
                        <ChartColumnIncreasing className="h-5 w-5 transition-all group-hover:scale-110" />
                        <span className="sr-only">Dashboard</span>
                    </Link>
                </TooltipTrigger>
                <TooltipContent side="right">Dashboard</TooltipContent>
            </Tooltip>
            <Tooltip>
                <TooltipTrigger asChild>
                    <Link
                        href="/samples"
                        className={currentPath === "/samples" ? activeStyle : inactiveStyle}
                        prefetch={false}
                    >
                        <Pipette className="h-5 w-5 transition-all group-hover:scale-110" />
                        <span className="sr-only">Samples</span>
                    </Link>
                </TooltipTrigger>
                <TooltipContent side="right">Samples</TooltipContent>
            </Tooltip>
        </nav>
        <nav className="mt-auto flex flex-col items-center gap-1 px-2 sm:py-5">
            <Tooltip>
                <TooltipTrigger asChild>
                    <Link
                        href="/recipes"
                        prefetch={false}
                        className="flex items-center justify-center rounded-xl p-2 transition-all hover:scale-110 hover:bg-accent"
                    >
                        <Notebook className="h-5 w-5 transition-all group-hover:scale-110" />
                        <span className="sr-only">Recipes</span>
                    </Link>
                </TooltipTrigger>
                <TooltipContent side="right">Recipes</TooltipContent>
            </Tooltip>
            {authInfo.auth ? <Tooltip>
                <TooltipTrigger asChild>
                    <NavUser authInfo={authInfo.auth}></NavUser>

                </TooltipTrigger>
                <TooltipContent side="right">User</TooltipContent>
            </Tooltip> : <></>}

            <Tooltip>
                <TooltipTrigger asChild>
                    <span>
                        <ModeToggle />
                    </span>
                </TooltipTrigger>
                <TooltipContent side="right">Settings</TooltipContent>
            </Tooltip>
        </nav>
    </aside>)
}