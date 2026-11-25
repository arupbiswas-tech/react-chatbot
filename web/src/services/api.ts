export const API_URL: string = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
// Mock is on unless explicitly disabled with VITE_USE_MOCK=false
export const USE_MOCK: boolean = import.meta.env.VITE_USE_MOCK !== 'false'

export function delay(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

interface ErrorBody {
  // A string for our own errors; a list of { msg } objects for FastAPI validation errors.
  detail?: string | { msg?: string }[]
}

async function readErrorDetail(response: Response): Promise<string> {
  const fallback = `Request failed (${response.status})`
  try {
    const body = (await response.json()) as ErrorBody
    if (typeof body.detail === 'string') return body.detail
    if (Array.isArray(body.detail) && body.detail[0]?.msg) return body.detail[0].msg
  } catch {
    // body was not JSON; use the fallback
  }
  return fallback
}

/** fetch wrapper: friendly network errors, API error details, typed JSON result. */
export async function apiRequest<T>(path: string, init: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_URL}${path}`, init)
  } catch {
    throw new Error('Cannot reach the server. Is the API running?')
  }

  if (!response.ok) {
    throw new Error(await readErrorDetail(response))
  }

  return (await response.json()) as T
}
