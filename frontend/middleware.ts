import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

const VALID_ROUTES = ['/', '/enroll', '/verify']

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl
  const path = pathname.endsWith('/') && pathname !== '/' ? pathname.slice(0, -1) : pathname

  if (VALID_ROUTES.includes(path)) {
    return NextResponse.next()
  }
  return NextResponse.redirect(new URL('/', request.url))
}

export const config = {
  matcher: ['/((?!_next|api|favicon.ico|.*\\..*).*)'],
}
