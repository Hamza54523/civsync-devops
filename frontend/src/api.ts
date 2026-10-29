// Small helper for calling the Django REST API.
// All backend URLs start with /api (forwarded to Django by vite.config.ts).

export type HealthResponse = {
  status: string
  service: string
  database: string
}

export async function getHealth(): Promise<HealthResponse> {
  const response = await fetch('/api/health/', { credentials: 'include' })
  if (!response.ok) {
    throw new Error(`API returned HTTP ${response.status}`)
  }
  return response.json()
}
