import { useNavigate } from "react-router"

import { LearningProfileForm } from "@/features/profile/LearningProfileForm"

export function OnboardingPage() {
  const navigate = useNavigate()

  return (
    <main className="mx-auto flex w-full max-w-xl flex-col gap-6 px-4 py-8">
      <div className="space-y-2">
        <p className="text-sm font-medium text-primary">Set up</p>
        <h1 className="text-3xl font-semibold tracking-tight">Let’s shape your practice</h1>
        <p className="text-muted-foreground">
          Pick the language you understand, the language you want to learn, and a daily goal.
        </p>
      </div>
      <div className="rounded-[2rem] bg-card p-6 shadow-sm ring-1 ring-foreground/8">
        <LearningProfileForm
          submitLabel="Save and continue"
          onSaved={() => navigate("/dashboard")}
        />
      </div>
    </main>
  )
}
