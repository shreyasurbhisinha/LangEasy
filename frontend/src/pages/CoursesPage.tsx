import { useQuery } from "@tanstack/react-query"
import { Link } from "react-router"

import { Button } from "@/components/ui/button"
import { useAuth } from "@/features/auth/AuthProvider"
import { languageName, languagePairLabel } from "@/lib/languages"
import { fetchCourses, fetchLanguages } from "@/services/catalog"

export function CoursesPage() {
  const auth = useAuth()
  const token = auth.session?.access_token ?? ""
  const languagesQuery = useQuery({ queryKey: ["languages"], queryFn: fetchLanguages })
  const coursesQuery = useQuery({
    queryKey: ["courses", token],
    enabled: Boolean(token),
    queryFn: () => fetchCourses(token),
  })

  return (
    <main className="mx-auto flex w-full max-w-5xl flex-col gap-6 px-4 py-8">
      <div className="space-y-2">
        <p className="text-sm font-medium text-primary">Your path</p>
        <h1 className="text-3xl font-semibold tracking-tight">Courses</h1>
        <p className="text-muted-foreground">
          Follow the lessons in order. Each one is a short A1 session.
        </p>
      </div>

      <section className="flex flex-wrap gap-2">
        {languagesQuery.data?.map((language) => (
          <span key={language.code} className="rounded-full bg-card px-3 py-1.5 text-sm ring-1 ring-foreground/8">
            {language.name}
          </span>
        ))}
      </section>

      {coursesQuery.isLoading ? <p role="status">Loading courses...</p> : null}
      {coursesQuery.isError ? (
        <p role="alert" className="text-destructive">
          {coursesQuery.error.message}
        </p>
      ) : null}
      {coursesQuery.data?.items.length === 0 ? (
        <p className="rounded-3xl bg-card p-5 ring-1 ring-foreground/8">
          No published courses are available for your current language pair.
        </p>
      ) : null}

      <ul className="grid gap-4">
        {coursesQuery.data?.items.map((course) => (
          <li key={course.id} className="rounded-[2rem] bg-card p-6 shadow-sm ring-1 ring-foreground/8">
            <p className="text-sm text-primary">
              {languagePairLabel(course.explanation_language_code, course.target_language_code)}
            </p>
            <h2 className="mt-2 text-2xl font-semibold">{course.title}</h2>
            <p className="mt-2 text-sm text-muted-foreground">
              {course.lesson_count} lessons · {course.level} · explained in{" "}
              {languageName(course.explanation_language_code)}
            </p>
            <Button asChild className="mt-5 h-11 px-5">
              <Link to={`/courses/${course.id}`}>Open course</Link>
            </Button>
          </li>
        ))}
      </ul>
    </main>
  )
}
