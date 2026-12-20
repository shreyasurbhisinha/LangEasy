import { render, screen } from "@testing-library/react"
import { MemoryRouter, Route, Routes } from "react-router"
import { describe, expect, it } from "vitest"

import { AuthProvider } from "@/features/auth/AuthProvider"
import { RequireAuth } from "@/features/auth/RequireAuth"

describe("RequireAuth", () => {
  it("sends unauthenticated visitors to login when Supabase is not configured", async () => {
    render(
      <AuthProvider>
        <MemoryRouter initialEntries={["/dashboard"]}>
          <Routes>
            <Route
              path="/dashboard"
              element={
                <RequireAuth>
                  <p>Private dashboard</p>
                </RequireAuth>
              }
            />
            <Route path="/login" element={<p>Login screen</p>} />
          </Routes>
        </MemoryRouter>
      </AuthProvider>,
    )

    expect(await screen.findByText("Login screen")).toBeInTheDocument()
    expect(screen.queryByText("Private dashboard")).not.toBeInTheDocument()
  })
})
