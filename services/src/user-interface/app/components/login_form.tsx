"use client"
import { Bug } from "lucide-react"

import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import Image from 'next/image';
import { useRouter } from "next/navigation"
import {BASE_URL} from "@/config"

export function LoginForm({
  className,
  ...props
}: React.ComponentPropsWithoutRef<"div">) {
  const router = useRouter()
  return (
    <div className={cn("flex flex-col gap-6", className)} {...props}>
      <div className="flex flex-col gap-6">
        <div className="flex flex-col items-center gap-2">
          <a
            href="#"
            className="flex flex-col items-center gap-2 font-medium"
          >
            <div className="flex h-8 w-8 items-center justify-center rounded-md">
              <Bug className="size-6" />
            </div>
            <span className="sr-only">Acme Inc.</span>
          </a>
          <h1 className="text-xl font-bold">Nasekomo Smartlab</h1>
          <h1>Sign in</h1>
        </div>
        <div className="flex flex-col gap-6">
          <div className="grid gap-2">
            <Label htmlFor="email">Email</Label>
            <Input
              id="email"
              type="email"
              placeholder="user@nasekomo.life"
              required
            />
          </div>
          <Button type="submit" className="w-full">
            Login
          </Button>
        </div>
        <div className="relative text-center text-sm after:absolute after:inset-0 after:top-1/2 after:z-0 after:flex after:items-center after:border-t after:border-border">
          <span className="relative z-10 bg-background px-2 text-muted-foreground">
          </span>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">

          <Button variant="outline" className="w-full col-span-2" onClick={() => { router.push(`${BASE_URL}/microsoft/login`) }}>
            <div className="relative w-5 h-5 mx-1.5" >
              <Image src="win.svg" fill={true} alt="ms logo" />
            </div>
            Sign in with Microsoft
          </Button>
        </div>
      </div>
    </div>
  )
}
