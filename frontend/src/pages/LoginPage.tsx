import { zodResolver } from "@hookform/resolvers/zod"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { Link, useNavigate } from "react-router"
import { z } from "zod"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { AuthCard } from "@/features/auth/AuthCard"
import { GoogleSignInButton } from "@/features/auth/GoogleSignInButton"
import { isSupabaseConfigured, supabase } from "@/lib/supabase"

const loginSchema = z.object({
  email: z.email("Enter a valid email"),
  password: z.string().min(8, "Password must be at least 8 characters"),
})

type LoginValues = z.infer<typeof loginSchema>

export function LoginPage() {
  const navigate = useNavigate()
  const [formError, setFormError] = useState<string | null>(null)
  const form = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  })

  async function onSubmit(values: LoginValues) {
    setFormError(null)
    if (!supabase) {
      setFormError("Sign-in is not available yet.")
      return
    }
    const { error } = await supabase.auth.signInWithPassword(values)
    if (error) {
      setFormError(error.message)
      return
    }
    navigate("/dashboard")
  }

  return (
    <AuthCard
      title="Welcome back"
      description="Continue your five-minute practice."
      footer={
        <p>
          New here?{" "}
          <Link className="font-medium text-foreground underline-offset-4 hover:underline" to="/signup">
            Create an account
          </Link>
        </p>
      }
    >
      {!isSupabaseConfigured ? (
        <p role="status">Sign-in is not available yet.</p>
      ) : (
        <GoogleSignInButton />
      )}
      <div className="flex items-center gap-3 text-xs text-muted-foreground">
        <span className="h-px flex-1 bg-border" />
        or use email
        <span className="h-px flex-1 bg-border" />
      </div>
      <form className="space-y-4" onSubmit={form.handleSubmit(onSubmit)} noValidate>
        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input id="email" type="email" autoComplete="email" {...form.register("email")} />
          {form.formState.errors.email ? (
            <p className="text-sm text-destructive">{form.formState.errors.email.message}</p>
          ) : null}
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">Password</Label>
          <Input
            id="password"
            type="password"
            autoComplete="current-password"
            {...form.register("password")}
          />
          {form.formState.errors.password ? (
            <p className="text-sm text-destructive">{form.formState.errors.password.message}</p>
          ) : null}
        </div>
        {formError ? (
          <p role="alert" className="text-sm text-destructive">
            {formError}
          </p>
        ) : null}
        <Button type="submit" className="h-11 w-full" disabled={form.formState.isSubmitting}>
          Log in
        </Button>
        <p>
          <Link className="text-sm text-muted-foreground underline-offset-4 hover:underline" to="/forgot-password">
            Forgot password
          </Link>
        </p>
      </form>
    </AuthCard>
  )
}
