import { zodResolver } from "@hookform/resolvers/zod"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { Link } from "react-router"
import { z } from "zod"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { AuthCard } from "@/features/auth/AuthCard"
import { GoogleSignInButton } from "@/features/auth/GoogleSignInButton"
import { isSupabaseConfigured, supabase } from "@/lib/supabase"

const signupSchema = z.object({
  email: z.email("Enter a valid email"),
  password: z.string().min(8, "Password must be at least 8 characters"),
})

type SignupValues = z.infer<typeof signupSchema>

export function SignupPage() {
  const [message, setMessage] = useState<string | null>(null)
  const [formError, setFormError] = useState<string | null>(null)
  const form = useForm<SignupValues>({
    resolver: zodResolver(signupSchema),
    defaultValues: { email: "", password: "" },
  })

  async function onSubmit(values: SignupValues) {
    setFormError(null)
    setMessage(null)
    if (!supabase) {
      setFormError("Sign-in is not available yet.")
      return
    }
    const { error } = await supabase.auth.signUp({
      email: values.email,
      password: values.password,
      options: { emailRedirectTo: `${window.location.origin}/login` },
    })
    if (error) {
      setFormError(error.message)
      return
    }
    setMessage("Check your email to confirm the account before logging in.")
  }

  return (
    <AuthCard
      title="Create an account"
      description="Start with Google, or use email if you prefer."
      footer={
        <p>
          Already learning?{" "}
          <Link className="font-medium text-foreground underline-offset-4 hover:underline" to="/login">
            Log in
          </Link>
        </p>
      }
    >
      {isSupabaseConfigured ? <GoogleSignInButton /> : null}
      <div className="flex items-center gap-3 text-xs text-muted-foreground">
        <span className="h-px flex-1 bg-border" />
        or use email
        <span className="h-px flex-1 bg-border" />
      </div>
      <form className="space-y-4" onSubmit={form.handleSubmit(onSubmit)} noValidate>
        <div className="space-y-2">
          <Label htmlFor="signup-email">Email</Label>
          <Input id="signup-email" type="email" autoComplete="email" {...form.register("email")} />
        </div>
        <div className="space-y-2">
          <Label htmlFor="signup-password">Password</Label>
          <Input
            id="signup-password"
            type="password"
            autoComplete="new-password"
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
        {message ? <p role="status">{message}</p> : null}
        <Button type="submit" className="h-11 w-full" disabled={form.formState.isSubmitting}>
          Sign up
        </Button>
      </form>
    </AuthCard>
  )
}
