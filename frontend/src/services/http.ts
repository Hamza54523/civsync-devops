// LAYER 1 (Presentation) -> LAYER 2 (Service/API): the ONLY place the React app talks to Django.
// One small helper for every call to the Django REST API.
// - Sends cookies (the session) with every request.
// - Adds the CSRF token header that Django requires for POST/PATCH.
// - Turns Django error responses into an ApiError the forms can display.

export type FieldErrors = Record<string, string[]>

export class ApiError extends Error {
  status: number
  fieldErrors: FieldErrors
  code: string          // machine-readable reason from the server, e.g. "email_not_verified"
  constructor(status: number, message: string, fieldErrors: FieldErrors, code = '') {
    super(message)
    this.status = status
    this.fieldErrors = fieldErrors
    this.code = code
  }
}

function getCookie(name: string): string {
  const match = document.cookie.split('; ').find((c) => c.startsWith(name + '='))
  return match ? decodeURIComponent(match.split('=')[1]) : ''
}

export async function api<T>(url: string, options: { method?: string; body?: unknown } = {}): Promise<T> {
  const method = options.method ?? 'GET'
  const isForm = options.body instanceof FormData   // file uploads: the browser sets the multipart header
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (options.body !== undefined && !isForm) headers['Content-Type'] = 'application/json'
  if (method !== 'GET') headers['X-CSRFToken'] = getCookie('csrftoken')

  const response = await fetch(url, {
    method,
    headers,
    credentials: 'include',
    body: options.body === undefined ? undefined : isForm ? (options.body as FormData) : JSON.stringify(options.body),
  })

  const data = response.status === 204 ? null : await response.json().catch(() => null)
  if (!response.ok) {
    // Django sends either {"detail": "..."} or {"field": ["error", ...]}.
    const fieldErrors: FieldErrors = {}
    let message = 'Something went wrong. Please try again.'
    let code = ''
    if (data && typeof data === 'object') {
      for (const [key, value] of Object.entries(data as Record<string, unknown>)) {
        if (key === 'detail') message = String(value)
        else if (key === 'code') code = String(value)
        else fieldErrors[key] = Array.isArray(value) ? value.map(String) : [String(value)]
      }
      if (!('detail' in data) && Object.keys(fieldErrors).length) message = 'Please correct the highlighted fields.'
    }
    if (response.status === 429) message = 'Too many attempts. Please wait a minute and try again.'
    throw new ApiError(response.status, message, fieldErrors, code)
  }
  return data as T
}

export const post = <T>(url: string, body?: unknown) => api<T>(url, { method: 'POST', body })
export const patch = <T>(url: string, body?: unknown) => api<T>(url, { method: 'PATCH', body })
export const del = (url: string) => api<null>(url, { method: 'DELETE' })
