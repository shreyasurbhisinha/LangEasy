import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { render, screen } from "@testing-library/react"
import { MemoryRouter } from "react-router"
import { describe, expect, it } from "vitest"

import { AuthProvider } from "@/features/auth/AuthProvider"
import { HomePage } from "@/pages/HomePage"

describe("HomePage", () => {
  it("shows the learner landing page without a service status card", () => {
    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <MemoryRouter>
            <HomePage />
          </MemoryRouter>
        </AuthProvider>
      </QueryClientProvider>,
    )

    expect(
      screen.getByRole("heading", { name: "Learn a language in a few minutes a day." }),
    ).toBeInTheDocument()
    expect(screen.queryByText("Service status")).not.toBeInTheDocument()
    expect(screen.getByRole("link", { name: "Start learning" })).toBeInTheDocument()
  })
})