import { apiBaseUrl } from "@/lib/env"

export type Language = {
  code: string
  name: string
  native_name: string
}

export type LanguagePair = {
  explanation_language_code: string
  target_language_code: string
  published_course_count: number
}

export type CourseSummary = {
  id: string
  title: string
  explanation_language_code: string
  target_language_code: string
  level: string
  sequence_number: number
  lesson_count: number
}

export type LessonSummary = {
  id: string
  title: string
  sequence_number: number
  estimated_minutes: number
}

export type CourseDetail = CourseSummary & {
  lessons: LessonSummary[]
}

export type VocabularyItem = {
  id: string
  word: string
  pronunciation: string | null
  phonetic_text: string | null
  part_of_speech: string | null
  translation: string
  example_sentence: string | null
  example_translation: string | null
}

export type LessonStep = {
  id: string
  type: "intro" | "vocabulary" | "grammar" | "practice" | "summary"
  title?: string
  body?: string
  prompt?: string
  examples?: string[]
  vocabulary_ids?: string[]
}

export type LessonDetail = {
  id: string
  course_id: string
  title: string
  estimated_minutes: number
  sequence_number: number
  content: {
    schema_version: number
    steps: LessonStep[]
  }
  vocabulary: VocabularyItem[]
}

type Success<T> = {
  data: T
  message: string
}

async function readJson<T>(response: Response): Promise<T> {
  const body = await response.json()
  if (!response.ok) {
    throw new Error(body?.error?.message ?? "Request failed")
  }
  return (body as Success<T>).data
}

export async function fetchLanguages(): Promise<Language[]> {
  return readJson(await fetch(`${apiBaseUrl}/api/v1/languages`))
}

export async function fetchLanguagePairs(): Promise<LanguagePair[]> {
  return readJson(await fetch(`${apiBaseUrl}/api/v1/languages/pairs`))
}

export async function fetchCourses(token: string): Promise<{ items: CourseSummary[] }> {
  return readJson(
    await fetch(`${apiBaseUrl}/api/v1/courses`, {
      headers: { Authorization: `Bearer ${token}` },
    }),
  )
}

export async function fetchCourse(token: string, courseId: string): Promise<CourseDetail> {
  return readJson(
    await fetch(`${apiBaseUrl}/api/v1/courses/${courseId}`, {
      headers: { Authorization: `Bearer ${token}` },
    }),
  )
}

export async function fetchLesson(token: string, lessonId: string): Promise<LessonDetail> {
  return readJson(
    await fetch(`${apiBaseUrl}/api/v1/lessons/${lessonId}`, {
      headers: { Authorization: `Bearer ${token}` },
    }),
  )
}

export type LessonProgress = {
  lesson_id: string
  status: string
  current_step: number
  completed_at: string | null
}

export type LessonCompleteResult = LessonProgress & {
  xp_awarded: number
  already_completed: boolean
}

export async function fetchLessonProgress(
  token: string,
  lessonId: string,
): Promise<LessonProgress> {
  return readJson(
    await fetch(`${apiBaseUrl}/api/v1/lessons/${lessonId}/progress`, {
      headers: { Authorization: `Bearer ${token}` },
    }),
  )
}

export async function saveLessonProgress(
  token: string,
  lessonId: string,
  currentStep: number,
): Promise<LessonProgress> {
  return readJson(
    await fetch(`${apiBaseUrl}/api/v1/lessons/${lessonId}/progress`, {
      method: "PUT",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ current_step: currentStep }),
    }),
  )
}

export async function completeLesson(
  token: string,
  lessonId: string,
): Promise<LessonCompleteResult> {
  return readJson(
    await fetch(`${apiBaseUrl}/api/v1/lessons/${lessonId}/complete`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    }),
  )
}
