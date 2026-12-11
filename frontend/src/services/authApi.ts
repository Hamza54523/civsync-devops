// Calls to the accounts module (WBS 5.1). One function per endpoint in backend/accounts/api/urls.py.
import type { Officer, User } from '../types'
import { api, patch, post } from './http'

type Msg = { detail: string }

export const authApi = {
  csrf: () => api<Msg>('/api/auth/csrf/'),
  me: () => api<{ user: User | null }>('/api/auth/me/'),
  register: (form: Record<string, string>) => post<Msg & { email: string }>('/api/auth/register/', form),
  verifyEmail: (email: string, code: string) => post<Msg>('/api/auth/verify-email/', { email, code }),
  resendCode: (email: string) => post<Msg>('/api/auth/verify-email/resend/', { email }),
  login: (email: string, password: string) => post<{ user: User }>('/api/auth/login/', { email, password }),
  logout: () => post<Msg>('/api/auth/logout/'),
  changePassword: (form: Record<string, string>) => post<Msg & { user: User }>('/api/auth/password-change/', form),
  requestReset: (email: string) => post<Msg>('/api/auth/password-reset/', { email }),
  confirmReset: (form: Record<string, string>) => post<Msg>('/api/auth/password-reset/confirm/', form),
}

export const officerApi = {
  list: () => api<Officer[]>('/api/admin/officers/'),
  create: (form: Record<string, unknown>) => post<Officer>('/api/admin/officers/', form),
  update: (id: number, form: Record<string, unknown>) => patch<Officer>(`/api/admin/officers/${id}/`, form),
  setActive: (id: number, active: boolean) => post<Officer>(`/api/admin/officers/${id}/${active ? 'activate' : 'deactivate'}/`),
}
