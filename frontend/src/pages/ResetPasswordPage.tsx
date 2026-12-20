import { zodResolver } from "@hookform/resolvers/zod"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { useNavigate } from "react-router"
import { z } from "zod"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { AuthCard } from "@/features/auth/AuthCard"
import { supabase } from "@/lib/supabase"

const schema = z.object({
  password: z.string().min(8, "Password must be at least 8 characters"),
})

export function ResetPasswordPage() {
  const navigate = useNavigate()
  const [formError, setFormError] = useState<string | null>(null)
  const form = useForm<z.infer<typeof schema>>({
    resolver: zodResolver(schema),
    defaultValues: { password: "" },
  })

  async function onSubmit(values: z.infer<typeof schema>) {
    setFormError(null)
    if (!supabase) {
      setFormError("Sign-in is not available yet.")
      return
    }
    const { error } = await supabase.auth.updateUser({ password: values.password })
    if (error) {
      setFormError(error.message)
      return
    }
    navigate("/login")
  }

  return (
    <AuthCard title="Choose a new password" description="Use the link from your reset email.">
      <form className="space-y-4" onSubmit={form.handleSubmit(onSubmit)} noValidate>
        <div className="space-y-2">
          <Label htmlFor="new-password">New password</Label>
          <Input
            id="new-password"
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
        <Button type="submit" className="h-11 w-full" disabled={form.formState.isSubmitting}>
          Update password
        </Button>
      </form>
    </AuthCard>
  )
}
