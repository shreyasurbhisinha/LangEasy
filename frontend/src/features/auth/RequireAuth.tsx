import type { ReactNode } from "react"
import { Navigate, useLocation } from "react-router"

import { useAuth } from "@/features/auth/AuthProvider"

export function RequireAuth({ children }: { children: ReactNode }) {
  const auth = useAuth()
  const location = useLocation()

  if (!auth.configured) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />
  }

  if (auth.loading) {
    return (
      <main className="mx-auto flex min-h-svh max-w-md items-center px-4 py-16">
        <p role="status" className="text-muted-foreground">
          Checking your session...
        </p>
      </main>
    )
  }

  if (!auth.session) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />
  }

  return children
}
