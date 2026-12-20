import { zodResolver } from "@hookform/resolvers/zod"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { Link } from "react-router"
import { z } from "zod"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { AuthCard } from "@/features/auth/AuthCard"
import { supabase } from "@/lib/supabase"

const schema = z.object({ email: z.email("Enter a valid email") })

export function ForgotPasswordPage() {
  const [message, setMessage] = useState<string | null>(null)
  const [formError, setFormError] = useState<string | null>(null)
  const form = useForm<z.infer<typeof schema>>({
    resolver: zodResolver(schema),
    defaultValues: { email: "" },
  })

  async function onSubmit(values: z.infer<typeof schema>) {
    setFormError(null)
    setMessage(null)
    if (!supabase) {
      setFormError("Sign-in is not available yet.")
      return
    }
    const { error } = await supabase.auth.resetPasswordForEmail(values.email, {
      redirectTo: `${window.location.origin}/reset-password`,
    })
    if (error) {
      setFormError(error.message)
      return
    }
    setMessage("If that email can receive messages, a reset link is on the way.")
  }

  return (
    <AuthCard
      title="Reset password"
      description="Enter your email and we will send a reset link."
      footer={
        <Link className="font-medium text-foreground underline-offset-4 hover:underline" to="/login">
          Back to login
        </Link>
      }
    >
      <form className="space-y-4" onSubmit={form.handleSubmit(onSubmit)} noValidate>
        <div className="space-y-2">
          <Label htmlFor="reset-email">Email</Label>
          <Input id="reset-email" type="email" autoComplete="email" {...form.register("email")} />
        </div>
        {formError ? (
          <p role="alert" className="text-sm text-destructive">
            {formError}
          </p>
        ) : null}
        {message ? <p role="status">{message}</p> : null}
        <Button type="submit" className="h-11 w-full" disabled={form.formState.isSubmitting}>
          Send reset link
        </Button>
      </form>
    </AuthCard>
  )
}
