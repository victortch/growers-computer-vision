import {
    LogOut,
} from "lucide-react"

import {
    Avatar,
    AvatarFallback,
    AvatarImage,
} from "@/components/ui/avatar"

import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuLabel,
    DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { Button } from "@/components/ui/button"
import { useRouter } from "next/navigation"
import {BASE_URL} from "@/config"
import { useContext } from "react"
import { AuthContext, UserContextType } from "../auth_context"



export function NavUser({
    authInfo
}: {
    authInfo: UserContextType
}) {
    const auth = useContext(AuthContext)
    const router = useRouter()
    return (
        <DropdownMenu>
            <DropdownMenuTrigger asChild>
                <div className="flex items-center gap-2 px-1 py-1.5 text-left text-sm">
                    <Button
                        variant={"outline"}
                        size="icon"
                        className="hover:opacity-80 transition-opacity"
                    >
                        <Avatar className="h-8 w-8 rounded-lg">
                            <AvatarImage src={authInfo.picture} alt={authInfo.display_name} />
                            <AvatarFallback className="rounded-lg">{authInfo.first_name.slice(0, 1)}</AvatarFallback>
                        </Avatar>
                    </Button>
                </div>
            </DropdownMenuTrigger>
            <DropdownMenuContent
                className="w-[--radix-dropdown-menu-trigger-width] min-w-56 rounded-lg"
                align="start"
                side="right"
                sideOffset={4}
            >
                <DropdownMenuLabel className="p-0 font-normal">
                    <div className="flex items-center gap-2 px-1 py-1.5 text-left text-sm">
                        <Avatar className="h-8 w-8 rounded-lg">
                            <AvatarImage src={authInfo.picture} alt={authInfo.first_name} />
                            <AvatarFallback className="rounded-lg">{authInfo.first_name.slice(0, 1)}</AvatarFallback>
                        </Avatar>
                        <div className="grid flex-1 text-left text-sm leading-tight">
                            <span className="truncate font-semibold">{authInfo.display_name}</span>
                            <span className="truncate text-xs">{authInfo.email}</span>
                        </div>
                    </div>
                </DropdownMenuLabel>
                <DropdownMenuItem onClick={() => {
                    router.push(`${BASE_URL}/microsoft/logout`)
                    auth.setAuth(null)
                }}>
                    <LogOut />
                    Log out
                </DropdownMenuItem>
            </DropdownMenuContent>
        </DropdownMenu>
    )
}
