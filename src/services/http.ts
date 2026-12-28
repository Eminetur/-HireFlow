const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8010/api/v1').replace(/\/$/, '')

export function getToken(): string | null {
  return localStorage.getItem('hireflow_access_token')
}

export function saveToken(token: string) {
  localStorage.setItem('hireflow_access_token', token)
}

export function clearToken() {
  localStorage.removeItem('hireflow_access_token')
}

export async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  headers.set('Accept', 'application/json')

  if (options.body && !(options.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json')
  }

  const token = getToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  })

  if (!response.ok) {
    let message = `Request failed (${response.status})`

    try {
      const body = await response.json()
      message = body.detail || message
    } catch {
      // Keep the default HTTP error message.
    }

    throw new Error(message)
  }

  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}
