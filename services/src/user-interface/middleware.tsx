"use server"

import { NextRequest, NextResponse } from 'next/server'
import { CLUSTER_BACKEND_URL } from './config'


// 1. Specify protected and public routes
const protectedRoutes = ['/samples']
const publicRoutes = ['/login', '/']

export default async function middleware(req: NextRequest) {
  // 2. Check if the current route is protected or public
  const path = req.nextUrl.pathname
  const isProtectedRoute = protectedRoutes.includes(path)
  const isPublicRoute = publicRoutes.includes(path)

  if (isProtectedRoute) {
    const token = req.cookies.get("token")

    if (!token) {
      return NextResponse.redirect(new URL('/api/microsoft/login', req.nextUrl))
    }

    try {
      const response = await fetch(`${CLUSTER_BACKEND_URL}/microsoft/me`, {
        method: 'GET',
        cache: "no-store",
        credentials: "include", // Ensure credentials (cookies/auth headers) are sent if required
        headers: { Cookie: `token=${token.value}` }
      });

      if (!response.ok)
        return NextResponse.redirect(new URL('/api/microsoft/login', req.nextUrl))
    }
    catch (error) {
      console.error(error)
      return NextResponse.redirect(new URL('/api/microsoft/login', req.nextUrl))
    }

  }

  // 5. Redirect to /dashboard if the user is authenticated
  if (
    isPublicRoute &&
    !req.nextUrl.pathname.startsWith('/')
  ) {
    return NextResponse.redirect(new URL('/', req.nextUrl))
  }

  return NextResponse.next()
}

// Routes Middleware should not run on
export const config = {
  matcher: ['/((?!api|_next/static|_next/image|.*\\.png$).*)'],
}
