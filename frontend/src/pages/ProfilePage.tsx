import { LearningProfileForm } from "@/features/profile/LearningProfileForm"

export function ProfilePage() {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-col gap-6 px-4 py-8">
      <div className="space-y-2">
        <p className="text-sm font-medium text-primary">Preferences</p>
        <h1 className="text-3xl font-semibold tracking-tight">Learning profile</h1>
        <p className="text-muted-foreground">Change your languages, daily goal, or timezone.</p>
      </div>
      <div className="rounded-[2rem] bg-card p-6 shadow-sm ring-1 ring-foreground/8">
        <LearningProfileForm submitLabel="Save preferences" />
      </div>
    </main>
  )
}
