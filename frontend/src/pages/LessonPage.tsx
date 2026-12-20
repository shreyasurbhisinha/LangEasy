import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { X } from "lucide-react"
import { useState } from "react"
import { Link, useParams } from "react-router"

import { Button } from "@/components/ui/button"
import { ProgressBar } from "@/components/ui/progress-bar"
import { useAuth } from "@/features/auth/AuthProvider"
import {
  completeLesson,
  fetchLesson,
  fetchLessonProgress,
  saveLessonProgress,
  type LessonStep,
  type VocabularyItem,
} from "@/services/catalog"

function StepBlock({
  step,
  vocabulary,
}: {
  step: LessonStep
  vocabulary: VocabularyItem[]
}) {
  if (step.type === "vocabulary") {
    const items = vocabulary.filter((item) => step.vocabulary_ids?.includes(item.id))
    return (
      <section className="space-y-4">
        <h2 className="text-2xl font-semibold">New words</h2>
        <ul className="grid gap-3">
          {items.map((item) => (
            <li key={item.id} className="rounded-3xl bg-card p-4 shadow-sm ring-1 ring-foreground/8">
              <p className="text-xl font-semibold">{item.word}</p>
              <p className="text-muted-foreground">{item.translation}</p>
              {item.example_sentence ? (
                <p className="mt-3 text-sm">
                  {item.example_sentence}
                  {item.example_translation ? (
                    <span className="block text-muted-foreground">{item.example_translation}</span>
                  ) : null}
                </p>
              ) : null}
            </li>
          ))}
        </ul>
      </section>
    )
  }

  return (
    <section className="space-y-4 rounded-[2rem] bg-card p-6 shadow-sm ring-1 ring-foreground/8">
      <p className="text-sm font-medium capitalize text-primary">{step.type}</p>
      <h2 className="text-2xl font-semibold">{step.title ?? step.type}</h2>
      {step.body ? <p className="text-lg leading-8">{step.body}</p> : null}
      {step.prompt ? <p className="text-lg leading-8">{step.prompt}</p> : null}
      {step.examples?.map((example) => (
        <p key={example} className="rounded-2xl bg-muted px-4 py-3 text-sm">
          {example}
        </p>
      ))}
    </section>
  )
}

export function LessonPage() {
  const { lessonId = "" } = useParams()
  const auth = useAuth()
  const token = auth.session?.access_token ?? ""
  const queryClient = useQueryClient()
  const [completeMessage, setCompleteMessage] = useState<string | null>(null)
  const lessonQuery = useQuery({
    queryKey: ["lesson", lessonId, token],
    enabled: Boolean(token && lessonId),
    queryFn: () => fetchLesson(token, lessonId),
  })
  const progressQuery = useQuery({
    queryKey: ["lesson-progress", lessonId, token],
    enabled: Boolean(token && lessonId),
    queryFn: () => fetchLessonProgress(token, lessonId),
  })
  const saveProgress = useMutation({
    mutationFn: (currentStep: number) => saveLessonProgress(token, lessonId, currentStep),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["lesson-progress", lessonId] })
    },
  })
  const complete = useMutation({
    mutationFn: () => completeLesson(token, lessonId),
    onSuccess: async (result) => {
      setCompleteMessage(
        result.already_completed
          ? "Lesson already completed."
          : `Lesson completed. +${result.xp_awarded} XP.`,
      )
      await queryClient.invalidateQueries({ queryKey: ["lesson-progress", lessonId] })
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] })
    },
  })

  const steps = lessonQuery.data?.content.steps ?? []
  const currentStep = progressQuery.data?.current_step ?? 0
  const step = steps[currentStep]
  const isLast = steps.length > 0 && currentStep >= steps.length - 1
  const completed = progressQuery.data?.status === "completed"
  const coursePath = lessonQuery.data ? `/courses/${lessonQuery.data.course_id}` : "/courses"

  async function goTo(nextStep: number) {
    setCompleteMessage(null)
    await saveProgress.mutateAsync(nextStep)
  }

  return (
    <div className="min-h-svh bg-background">
      <header className="sticky top-0 z-20 border-b border-border/80 bg-background/90 backdrop-blur">
        <div className="mx-auto flex h-16 w-full max-w-3xl items-center gap-3 px-4">
          <Button asChild variant="ghost" size="icon" className="size-11 rounded-full">
            <Link to={coursePath} aria-label="Close lesson">
              <X className="size-5" />
            </Link>
          </Button>
          <div className="flex-1">
            <ProgressBar
              value={steps.length === 0 ? 0 : currentStep + 1}
              max={Math.max(steps.length, 1)}
              label={
                lessonQuery.data
                  ? `Step ${currentStep + 1} of ${steps.length}`
                  : "Lesson progress"
              }
            />
          </div>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-3xl flex-col gap-6 px-4 py-8 pb-28">
        {lessonQuery.isLoading || progressQuery.isLoading ? (
          <p role="status">Loading lesson...</p>
        ) : null}
        {lessonQuery.isError ? <p role="alert">{lessonQuery.error.message}</p> : null}
        {progressQuery.isError ? <p role="alert">{progressQuery.error.message}</p> : null}
        {lessonQuery.data && step ? (
          <>
            <div>
              <h1 className="text-3xl font-semibold tracking-tight">{lessonQuery.data.title}</h1>
              <p className="text-muted-foreground">{lessonQuery.data.estimated_minutes} minutes</p>
            </div>
            <StepBlock step={step} vocabulary={lessonQuery.data.vocabulary} />
            {saveProgress.isError ? <p role="alert">{saveProgress.error.message}</p> : null}
            {complete.isError ? <p role="alert">{complete.error.message}</p> : null}
            {completeMessage ? (
              <p role="status" className="rounded-3xl bg-accent px-5 py-4 text-accent-foreground">
                {completeMessage}
              </p>
            ) : null}
            {completed ? (
              <p role="status">This lesson is complete. You can review the steps.</p>
            ) : null}
          </>
        ) : null}
      </main>

      {lessonQuery.data && step ? (
        <div className="fixed inset-x-0 bottom-0 border-t border-border/80 bg-card/95 px-4 py-3 backdrop-blur">
          <div className="mx-auto flex w-full max-w-3xl gap-3">
            <Button
              type="button"
              variant="secondary"
              className="h-12 flex-1"
              disabled={currentStep === 0 || saveProgress.isPending}
              onClick={() => void goTo(currentStep - 1)}
            >
              Back
            </Button>
            {!isLast ? (
              <Button
                type="button"
                className="h-12 flex-[2]"
                disabled={saveProgress.isPending}
                onClick={() => void goTo(currentStep + 1)}
              >
                Continue
              </Button>
            ) : (
              <Button
                type="button"
                className="h-12 flex-[2]"
                disabled={complete.isPending || completed}
                onClick={() => complete.mutate()}
              >
                Complete lesson
              </Button>
            )}
          </div>
        </div>
      ) : null}
    </div>
  )
}
