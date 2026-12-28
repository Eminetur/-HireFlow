import { apiRequest, clearToken, getToken, saveToken } from './http'

export interface AuthUser {
  id: number
  company_id: number
  full_name: string
  email: string
  role: string
  is_active: boolean
}

interface AuthResponse {
  access_token: string
  token_type: string
  user: AuthUser
}

let currentUser: AuthUser | null = null
let verificationPromise: Promise<AuthUser | null> | null = null

export async function login(email: string, password: string) {
  const result = await apiRequest<AuthResponse>('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })

  saveToken(result.access_token)
  currentUser = result.user
  return result.user
}

export async function register(data: { company_name: string; full_name: string; email: string; password: string }) {
  const result = await apiRequest<AuthResponse>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(data),
  })

  saveToken(result.access_token)
  currentUser = result.user
  return result.user
}

export async function getCurrentUser(): Promise<AuthUser | null> {
  if (!getToken()) {
    currentUser = null
    return null
  }

  if (currentUser) return currentUser

  if (!verificationPromise) {
    verificationPromise = apiRequest<AuthUser>('/auth/me')
      .then((user) => {
        currentUser = user
        return user
      })
      .catch(() => {
        logout()
        return null
      })
      .finally(() => {
        verificationPromise = null
      })
  }

  return verificationPromise
}

export function logout() {
  clearToken()
  currentUser = null
  verificationPromise = null
}
