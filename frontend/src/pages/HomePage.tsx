import { Clock3, Languages, Sparkles } from "lucide-react"
import { Link } from "react-router"

import { Button } from "@/components/ui/button"
import { useAuth } from "@/features/auth/AuthProvider"

const highlights = [
  {
    icon: Clock3,
    title: "Five-minute sessions",
    body: "Short A1 lessons that fit into a busy day.",
  },
  {
    icon: Languages,
    title: "English, French, German",
    body: "Learn with the language you already understand.",
  },
  {
    icon: Sparkles,
    title: "Pick up where you left off",
    body: "Lessons save your place, so a refresh does not lose progress.",
  },
]

export function HomePage() {
  const auth = useAuth()
  const signedIn = Boolean(auth.session)

  return (
    <main className="mx-auto flex min-h-svh w-full max-w-5xl flex-col px-4 py-8">
      <header className="mb-12 flex items-center justify-between gap-4">
        <p className="flex items-center gap-2 font-semibold tracking-tight">
          <span className="grid size-9 place-items-center rounded-2xl bg-primary text-sm text-primary-foreground">
            Le
          </span>
          LangEasy
        </p>
        <div className="flex gap-2">
          {signedIn ? (
            <Button asChild className="h-11 px-5">
              <Link to="/dashboard">Open dashboard</Link>
            </Button>
          ) : (
            <>
              <Button asChild variant="ghost" className="h-11 px-4">
                <Link to="/login">Log in</Link>
              </Button>
              <Button asChild className="h-11 px-5">
                <Link to="/signup">Get started</Link>
              </Button>
            </>
          )}
        </div>
      </header>

      <section className="grid items-center gap-10 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="space-y-6">
          <p className="text-sm font-medium text-primary">A calmer way to practice</p>
          <h1 className="max-w-xl text-4xl font-semibold tracking-tight sm:text-5xl">
            Learn a language in a few minutes a day.
          </h1>
          <p className="max-w-xl text-lg text-muted-foreground">
            LangEasy gives you a clear next lesson, short daily goals, and progress that stays
            with you after you close the page.
          </p>
          <div className="flex flex-wrap gap-3">
            <Button asChild className="h-12 px-6 text-base">
              <Link to={signedIn ? "/dashboard" : "/signup"}>
                {signedIn ? "Continue learning" : "Start learning"}
              </Link>
            </Button>
            {!signedIn ? (
              <Button asChild variant="secondary" className="h-12 px-6 text-base">
                <Link to="/login">I already have an account</Link>
              </Button>
            ) : null}
          </div>
        </div>

        <aside className="rounded-[2rem] bg-primary p-6 text-primary-foreground shadow-sm">
          <p className="text-sm text-primary-foreground/80">Today’s practice</p>
          <p className="mt-3 text-3xl font-semibold">Greetings</p>
          <p className="mt-2 text-primary-foreground/80">Lesson 1 · about 5 minutes</p>
          <div className="mt-8 space-y-3">
            {["Say hello and goodbye", "Learn 8 useful words", "Finish with a short recap"].map(
              (item) => (
                <p key={item} className="rounded-2xl bg-primary-foreground/10 px-4 py-3 text-sm">
                  {item}
                </p>
              ),
            )}
          </div>
        </aside>
      </section>

      <section className="mt-16 grid gap-4 md:grid-cols-3">
        {highlights.map((item) => {
          const Icon = item.icon
          return (
            <article key={item.title} className="rounded-3xl bg-card p-5 shadow-sm ring-1 ring-foreground/8">
              <Icon className="size-5 text-primary" aria-hidden="true" />
              <h2 className="mt-4 text-lg font-medium">{item.title}</h2>
              <p className="mt-2 text-sm text-muted-foreground">{item.body}</p>
            </article>
          )
        })}
      </section>
    </main>
  )
}
