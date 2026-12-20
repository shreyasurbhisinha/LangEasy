import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { useForm } from "react-hook-form"
import { z } from "zod"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { useAuth } from "@/features/auth/AuthProvider"
import { apiBaseUrl } from "@/lib/env"
import { fetchLanguages } from "@/services/catalog"

const schema = z
  .object({
    explanation_language_code: z.enum(["en", "fr", "de"]),
    target_language_code: z.enum(["en", "fr", "de"]),
    level: z.literal("A1"),
    daily_goal_minutes: z.union([z.literal(5), z.literal(10)]),
    timezone: z.string().min(1),
  })
  .refine((values) => values.explanation_language_code !== values.target_language_code, {
    message: "Choose two different languages",
    path: ["target_language_code"],
  })

type ProfileValues = z.infer<typeof schema>

async function authorizedFetch(path: string, token: string, init?: RequestInit) {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    ...init,
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  })
  const body = await response.json()
  if (!response.ok) {
    const error = new Error(body?.error?.message ?? "Request failed") as Error & {
      code?: string
    }
    error.code = body?.error?.code
    throw error
  }
  return body
}

function timezoneOptions(current: string) {
  const supported =
    typeof Intl.supportedValuesOf === "function" ? Intl.supportedValuesOf("timeZone") : []
  return Array.from(new Set([current, "UTC", "Asia/Kolkata", "Asia/Calcutta", ...supported]))
}

export function LearningProfileForm({
  submitLabel,
  onSaved,
}: {
  submitLabel: string
  onSaved?: () => void
}) {
  const auth = useAuth()
  const token = auth.session?.access_token ?? ""
  const queryClient = useQueryClient()
  const languagesQuery = useQuery({ queryKey: ["languages"], queryFn: fetchLanguages })
  const profileQuery = useQuery({
    queryKey: ["learning-profile", token],
    enabled: Boolean(token),
    queryFn: () => authorizedFetch("/api/v1/users/me/learning-profile", token),
    retry: false,
  })
  const defaults: ProfileValues = {
    explanation_language_code: "en",
    target_language_code: "fr",
    level: "A1",
    daily_goal_minutes: 5,
    timezone: Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC",
  }
  const form = useForm<ProfileValues>({
    resolver: zodResolver(schema),
    values: profileQuery.data?.data
      ? {
          explanation_language_code: profileQuery.data.data.explanation_language_code,
          target_language_code: profileQuery.data.data.target_language_code,
          level: "A1",
          daily_goal_minutes: profileQuery.data.data.daily_goal_minutes,
          timezone: profileQuery.data.data.timezone,
        }
      : defaults,
  })
  const save = useMutation({
    mutationFn: (values: ProfileValues) =>
      authorizedFetch("/api/v1/users/me/learning-profile", token, {
        method: "PUT",
        body: JSON.stringify(values),
      }),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["learning-profile"] })
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] })
      onSaved?.()
    },
  })

  if (profileQuery.isLoading || languagesQuery.isLoading) {
    return <p role="status">Loading preferences...</p>
  }

  if (languagesQuery.isError) {
    return <p role="alert">{languagesQuery.error.message}</p>
  }

  const missingProfile =
    profileQuery.isError &&
    (profileQuery.error as Error & { code?: string }).code === "LEARNING_PROFILE_REQUIRED"

  return (
    <form className="space-y-4" onSubmit={form.handleSubmit((values) => save.mutate(values))}>
      {missingProfile ? (
        <p role="status">Choose your languages, daily goal, and timezone to start.</p>
      ) : null}
      {profileQuery.isError && !missingProfile ? (
        <p role="alert">{profileQuery.error.message}</p>
      ) : null}
      <fieldset className="space-y-2">
        <legend className="text-sm font-medium">I already speak</legend>
        <div className="grid grid-cols-3 gap-2">
          {languagesQuery.data?.map((language) => {
            const selected = form.watch("explanation_language_code") === language.code
            return (
              <button
                key={language.code}
                type="button"
                className={`min-h-12 rounded-2xl px-3 text-sm font-medium ring-1 ${
                  selected
                    ? "bg-primary text-primary-foreground ring-primary"
                    : "bg-background ring-foreground/10"
                }`}
                onClick={() =>
                  form.setValue("explanation_language_code", language.code as "en" | "fr" | "de", {
                    shouldValidate: true,
                  })
                }
              >
                {language.name}
              </button>
            )
          })}
        </div>
      </fieldset>
      <fieldset className="space-y-2">
        <legend className="text-sm font-medium">I want to learn</legend>
        <div className="grid grid-cols-3 gap-2">
          {languagesQuery.data?.map((language) => {
            const selected = form.watch("target_language_code") === language.code
            return (
              <button
                key={language.code}
                type="button"
                className={`min-h-12 rounded-2xl px-3 text-sm font-medium ring-1 ${
                  selected
                    ? "bg-primary text-primary-foreground ring-primary"
                    : "bg-background ring-foreground/10"
                }`}
                onClick={() =>
                  form.setValue("target_language_code", language.code as "en" | "fr" | "de", {
                    shouldValidate: true,
                  })
                }
              >
                {language.name}
              </button>
            )
          })}
        </div>
        {form.formState.errors.target_language_code ? (
          <p className="text-sm text-destructive">
            {form.formState.errors.target_language_code.message}
          </p>
        ) : null}
      </fieldset>
      <fieldset className="space-y-2">
        <legend className="text-sm font-medium">Daily goal</legend>
        <div className="grid grid-cols-2 gap-2">
          {[5, 10].map((minutes) => {
            const selected = form.watch("daily_goal_minutes") === minutes
            return (
              <button
                key={minutes}
                type="button"
                className={`min-h-12 rounded-2xl px-3 text-sm font-medium ring-1 ${
                  selected
                    ? "bg-primary text-primary-foreground ring-primary"
                    : "bg-background ring-foreground/10"
                }`}
                onClick={() =>
                  form.setValue("daily_goal_minutes", minutes as 5 | 10, { shouldValidate: true })
                }
              >
                {minutes} minutes
              </button>
            )
          })}
        </div>
      </fieldset>
      <div className="space-y-2">
        <Label htmlFor="timezone">Timezone</Label>
        <Input id="timezone" list="timezone-options" {...form.register("timezone")} />
        <datalist id="timezone-options">
          {timezoneOptions(form.getValues("timezone") || defaults.timezone).map((zone) => (
            <option key={zone} value={zone} />
          ))}
        </datalist>
      </div>
      {save.isError ? <p role="alert">{save.error.message}</p> : null}
      {save.isSuccess ? <p role="status">Preferences saved.</p> : null}
      <Button type="submit" className="h-11 w-full" disabled={save.isPending}>
        {submitLabel}
      </Button>
    </form>
  )
}
