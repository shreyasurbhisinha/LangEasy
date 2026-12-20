import { BookOpen, House, UserRound } from "lucide-react"
import { NavLink, Outlet } from "react-router"

import { Button } from "@/components/ui/button"
import { useAuth } from "@/features/auth/AuthProvider"
import { cn } from "@/lib/utils"

const links = [
  { to: "/dashboard", label: "Home", icon: House },
  { to: "/courses", label: "Courses", icon: BookOpen },
  { to: "/profile", label: "Profile", icon: UserRound },
]

export function AppShell() {
  const auth = useAuth()

  return (
    <div className="min-h-svh bg-background pb-24 md:pb-0">
      <header className="sticky top-0 z-20 border-b border-border/80 bg-background/90 backdrop-blur">
        <div className="mx-auto flex h-16 w-full max-w-5xl items-center justify-between gap-4 px-4">
          <NavLink to="/dashboard" className="flex items-center gap-2 font-semibold tracking-tight">
            <span className="grid size-9 place-items-center rounded-2xl bg-primary text-sm text-primary-foreground">
              Le
            </span>
            LangEasy
          </NavLink>
          <nav className="hidden items-center gap-1 md:flex" aria-label="Primary">
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                className={({ isActive }) =>
                  cn(
                    "rounded-full px-4 py-2 text-sm font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground",
                    isActive && "bg-primary/10 text-primary",
                  )
                }
              >
                {link.label}
              </NavLink>
            ))}
          </nav>
          <Button type="button" variant="ghost" className="h-10 px-3" onClick={() => void auth.signOut()}>
            Log out
          </Button>
        </div>
      </header>
      <Outlet />
      <nav
        className="fixed inset-x-0 bottom-0 z-20 border-t border-border/80 bg-card/95 px-3 py-2 backdrop-blur md:hidden"
        aria-label="Primary"
      >
        <ul className="mx-auto grid max-w-lg grid-cols-3 gap-1">
          {links.map((link) => {
            const Icon = link.icon
            return (
              <li key={link.to}>
                <NavLink
                  to={link.to}
                  className={({ isActive }) =>
                    cn(
                      "flex min-h-12 flex-col items-center justify-center gap-1 rounded-2xl text-xs font-medium text-muted-foreground",
                      isActive && "bg-primary/10 text-primary",
                    )
                  }
                >
                  <Icon className="size-5" aria-hidden="true" />
                  {link.label}
                </NavLink>
              </li>
            )
          })}
        </ul>
      </nav>
    </div>
  )
}
