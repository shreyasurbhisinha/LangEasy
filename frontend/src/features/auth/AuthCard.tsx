import type { ReactNode } from "react"
import { Link } from "react-router"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

export function AuthCard({
  title,
  description,
  children,
  footer,
}: {
  title: string
  description: string
  children: ReactNode
  footer?: ReactNode
}) {
  return (
    <main className="mx-auto flex min-h-svh w-full max-w-md flex-col justify-center px-4 py-10">
      <Link to="/" className="mb-8 flex items-center gap-2 font-semibold tracking-tight">
        <span className="grid size-9 place-items-center rounded-2xl bg-primary text-sm text-primary-foreground">
          Le
        </span>
        LangEasy
      </Link>
      <Card className="shadow-sm">
        <CardHeader>
          <CardTitle className="text-2xl">{title}</CardTitle>
          <CardDescription>{description}</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">{children}</CardContent>
      </Card>
      {footer ? <div className="mt-4 text-sm text-muted-foreground">{footer}</div> : null}
    </main>
  )
}
