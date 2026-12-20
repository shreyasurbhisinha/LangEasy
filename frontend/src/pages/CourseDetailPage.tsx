import { useQuery } from "@tanstack/react-query"
import { Link, useParams } from "react-router"

import { Button } from "@/components/ui/button"
import { useAuth } from "@/features/auth/AuthProvider"
import { languagePairLabel } from "@/lib/languages"
import { fetchCourse } from "@/services/catalog"

export function CourseDetailPage() {
  const { courseId = "" } = useParams()
  const auth = useAuth()
  const token = auth.session?.access_token ?? ""
  const courseQuery = useQuery({
    queryKey: ["course", courseId, token],
    enabled: Boolean(token && courseId),
    queryFn: () => fetchCourse(token, courseId),
  })

  return (
    <main className="mx-auto flex w-full max-w-3xl flex-col gap-6 px-4 py-8">
      <Button asChild variant="ghost" className="h-10 w-fit px-0">
        <Link to="/courses">All courses</Link>
      </Button>
      {courseQuery.isLoading ? <p role="status">Loading course...</p> : null}
      {courseQuery.isError ? <p role="alert">{courseQuery.error.message}</p> : null}
      {courseQuery.data ? (
        <>
          <div className="space-y-2">
            <p className="text-sm font-medium text-primary">
              {languagePairLabel(
                courseQuery.data.explanation_language_code,
                courseQuery.data.target_language_code,
              )}
            </p>
            <h1 className="text-3xl font-semibold tracking-tight">{courseQuery.data.title}</h1>
            <p className="text-muted-foreground">Move through the lessons in order.</p>
          </div>
          <ol className="relative space-y-4 before:absolute before:top-4 before:bottom-4 before:left-5 before:w-px before:bg-border">
            {courseQuery.data.lessons.map((lesson) => (
              <li key={lesson.id} className="relative flex gap-4">
                <span className="z-10 grid size-10 shrink-0 place-items-center rounded-full bg-primary text-sm font-semibold text-primary-foreground">
                  {lesson.sequence_number}
                </span>
                <div className="flex-1 rounded-3xl bg-card p-4 shadow-sm ring-1 ring-foreground/8">
                  <p className="font-medium">{lesson.title}</p>
                  <p className="text-sm text-muted-foreground">{lesson.estimated_minutes} minutes</p>
                  <Button asChild className="mt-3 h-10 px-4">
                    <Link to={`/lessons/${lesson.id}`}>Open lesson</Link>
                  </Button>
                </div>
              </li>
            ))}
          </ol>
        </>
      ) : null}
    </main>
  )
}
