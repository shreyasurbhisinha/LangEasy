import { useQuery } from "@tanstack/react-query"
import { Link, Navigate } from "react-router"

import { Button } from "@/components/ui/button"
import { ProgressBar } from "@/components/ui/progress-bar"
import { useAuth } from "@/features/auth/AuthProvider"
import { apiBaseUrl } from "@/lib/env"
import { languagePairLabel } from "@/lib/languages"
import { fetchCourse, fetchCourses } from "@/services/catalog"

type DashboardData = {
  greeting_name: string
  daily_goal_minutes: number
  minutes_today: number
  current_streak: number
  longest_streak: number
  total_words_learned: number
  completed_lessons: number
  flashcards_due: number
  weekly_activity: Array<{
    activity_date: string
    minutes_spent: number
    lessons_completed: number
    xp_earned: number
  }>
}

async function fetchDashboard(token: string): Promise<DashboardData> {
  const response = await fetch(`${apiBaseUrl}/api/v1/dashboard`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  const body = await response.json()
  if (response.status === 409) {
    const error = new Error(body?.error?.message ?? "Onboarding required") as Error & {
      code?: string
    }
    error.code = body?.error?.code
    throw error
  }
  if (!response.ok) {
    throw new Error(body?.error?.message ?? "Request failed")
  }
  return body.data as DashboardData
}

export function DashboardPage() {
  const auth = useAuth()
  const token = auth.session?.access_token ?? ""
  const dashboardQuery = useQuery({
    queryKey: ["dashboard", token],
    enabled: Boolean(token),
    queryFn: () => fetchDashboard(token),
    retry: false,
  })
  const coursesQuery = useQuery({
    queryKey: ["courses", token],
    enabled: Boolean(token),
    queryFn: () => fetchCourses(token),
  })
  const firstCourse = coursesQuery.data?.items[0]
  const courseQuery = useQuery({
    queryKey: ["course", firstCourse?.id, token],
    enabled: Boolean(token && firstCourse?.id),
    queryFn: () => fetchCourse(token, firstCourse!.id),
  })

  const dashboardError = dashboardQuery.error as (Error & { code?: string }) | null
  if (dashboardError?.code === "LEARNING_PROFILE_REQUIRED") {
    return <Navigate to="/onboarding" replace />
  }

  const data = dashboardQuery.data
  const firstLesson = courseQuery.data?.lessons[0]
  const maxMinutes = Math.max(1, ...(data?.weekly_activity.map((day) => day.minutes_spent) ?? [1]))

  return (
    <main className="mx-auto flex w-full max-w-5xl flex-col gap-6 px-4 py-8">
      {dashboardQuery.isLoading ? <p role="status">Loading your dashboard...</p> : null}
      {dashboardQuery.isError ? (
        <div className="space-y-3 rounded-3xl bg-card p-5 ring-1 ring-foreground/8" role="alert">
          <p>{dashboardQuery.error.message}</p>
          <Button type="button" className="h-11" onClick={() => void dashboardQuery.refetch()}>
            Retry
          </Button>
        </div>
      ) : null}

      {data ? (
        <>
          <div className="space-y-2">
            <p className="text-sm font-medium text-primary">Today</p>
            <h1 className="text-3xl font-semibold tracking-tight">Hello, {data.greeting_name}.</h1>
            <p className="text-muted-foreground">
              {data.minutes_today >= data.daily_goal_minutes
                ? "Today's goal is complete. A short review still helps."
                : "One short lesson is enough to keep the habit going."}
            </p>
          </div>

          <section className="grid gap-4 lg:grid-cols-[1.3fr_0.7fr]">
            <article className="rounded-[2rem] bg-primary p-6 text-primary-foreground shadow-sm">
              <p className="text-sm text-primary-foreground/80">Continue learning</p>
              <h2 className="mt-2 text-2xl font-semibold">
                {firstCourse?.title ?? "Open your course"}
              </h2>
              <p className="mt-2 text-primary-foreground/80">
                {firstCourse
                  ? `${languagePairLabel(firstCourse.explanation_language_code, firstCourse.target_language_code)} · ${firstCourse.level}`
                  : "Your published course will appear here."}
              </p>
              {firstLesson ? (
                <p className="mt-2 text-sm text-primary-foreground/80">
                  First lesson: {firstLesson.title}
                </p>
              ) : null}
              <Button asChild variant="secondary" className="mt-6 h-11 px-5">
                <Link to={firstCourse ? `/courses/${firstCourse.id}` : "/courses"}>
                  {data.completed_lessons === 0 ? "Start course" : "Open course"}
                </Link>
              </Button>
            </article>

            <article className="rounded-[2rem] bg-card p-6 shadow-sm ring-1 ring-foreground/8">
              <ProgressBar
                value={data.minutes_today}
                max={data.daily_goal_minutes}
                label={`${data.minutes_today} / ${data.daily_goal_minutes} min`}
              />
              <dl className="mt-6 grid grid-cols-2 gap-4">
                <div>
                  <dt className="text-sm text-muted-foreground">Streak</dt>
                  <dd className="text-2xl font-semibold">{data.current_streak} days</dd>
                </div>
                <div>
                  <dt className="text-sm text-muted-foreground">Words learned</dt>
                  <dd className="text-2xl font-semibold">{data.total_words_learned}</dd>
                </div>
              </dl>
            </article>
          </section>

          {data.completed_lessons === 0 ? (
            <p role="status" className="rounded-3xl bg-accent px-5 py-4 text-accent-foreground">
              No lessons completed yet. Start with the first lesson in your course.
            </p>
          ) : (
            <p className="text-sm text-muted-foreground">{data.completed_lessons} lessons completed.</p>
          )}

          <section className="grid gap-4 md:grid-cols-2">
            <article className="rounded-3xl bg-card p-5 shadow-sm ring-1 ring-foreground/8">
              <h2 className="text-lg font-medium">This week</h2>
              <ul className="mt-4 grid grid-cols-7 gap-2">
                {data.weekly_activity.map((day) => (
                  <li key={day.activity_date} className="flex flex-col items-center gap-2 text-xs">
                    <div className="flex h-20 w-full items-end rounded-2xl bg-muted px-1 py-1">
                      <div
                        className="w-full rounded-xl bg-primary"
                        style={{ height: `${Math.max(8, (day.minutes_spent / maxMinutes) * 100)}%` }}
                      />
                    </div>
                    <span className="text-muted-foreground">{day.activity_date.slice(8)}</span>
                  </li>
                ))}
              </ul>
            </article>
            <article className="rounded-3xl bg-card p-5 shadow-sm ring-1 ring-foreground/8">
              <h2 className="text-lg font-medium">Review</h2>
              <p className="mt-3 text-3xl font-semibold">{data.flashcards_due}</p>
              <p className="mt-2 text-sm text-muted-foreground">
                {data.flashcards_due === 0
                  ? "No flashcards are due yet. Complete a lesson to add words for review."
                  : "These words are ready for review. The flashcard session is the next learning screen."}
              </p>
            </article>
          </section>
        </>
      ) : null}
    </main>
  )
}
