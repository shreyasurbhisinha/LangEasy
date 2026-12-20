import { BrowserRouter, Route, Routes } from "react-router"

import { AppShell } from "@/components/layout/AppShell"
import { RequireAuth } from "@/features/auth/RequireAuth"
import { CourseDetailPage } from "@/pages/CourseDetailPage"
import { CoursesPage } from "@/pages/CoursesPage"
import { DashboardPage } from "@/pages/DashboardPage"
import { ForgotPasswordPage } from "@/pages/ForgotPasswordPage"
import { HomePage } from "@/pages/HomePage"
import { LessonPage } from "@/pages/LessonPage"
import { LoginPage } from "@/pages/LoginPage"
import { OnboardingPage } from "@/pages/OnboardingPage"
import { ProfilePage } from "@/pages/ProfilePage"
import { ResetPasswordPage } from "@/pages/ResetPasswordPage"
import { SignupPage } from "@/pages/SignupPage"

export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/signup" element={<SignupPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />
        <Route
          element={
            <RequireAuth>
              <AppShell />
            </RequireAuth>
          }
        >
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/profile" element={<ProfilePage />} />
          <Route path="/onboarding" element={<OnboardingPage />} />
          <Route path="/courses" element={<CoursesPage />} />
          <Route path="/courses/:courseId" element={<CourseDetailPage />} />
        </Route>
        <Route
          path="/lessons/:lessonId"
          element={
            <RequireAuth>
              <LessonPage />
            </RequireAuth>
          }
        />
      </Routes>
    </BrowserRouter>
  )
}
