import { useState } from "react"

import { Button } from "@/components/ui/button"
import { supabase } from "@/lib/supabase"

export function GoogleSignInButton() {
  const [error, setError] = useState<string | null>(null)
  const [pending, setPending] = useState(false)

  async function onClick() {
    setError(null)
    if (!supabase) {
      setError("Sign-in is not available yet.")
      return
    }

    setPending(true)
    const { error: oauthError } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: {
        redirectTo: `${window.location.origin}/dashboard`,
      },
    })
    if (oauthError) {
      setPending(false)
      setError(oauthError.message)
    }
  }

  return (
    <div className="space-y-2">
      <Button
        type="button"
        variant="outline"
        className="h-11 w-full"
        disabled={pending}
        onClick={() => void onClick()}
      >
        {pending ? "Redirecting to Google..." : "Continue with Google"}
      </Button>
      {error ? (
        <p role="alert" className="text-sm text-destructive">
          {error}
        </p>
      ) : null}
    </div>
  )
}
