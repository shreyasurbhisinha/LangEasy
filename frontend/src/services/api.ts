import { apiBaseUrl } from "@/lib/env"

export type HealthResponse = {
  status: "ok" | "degraded"
}

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch(`${apiBaseUrl}/health`)
  const payload = (await response.json()) as HealthResponse

  if (!response.ok && payload.status !== "degraded") {
    throw new Error("The learning service is unavailable")
  }

  return payload
}
