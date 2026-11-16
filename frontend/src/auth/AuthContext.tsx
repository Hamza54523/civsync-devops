// Keeps track of who is logged in, for the whole React app.
// The role always comes from the server (/api/auth/me/), never from the browser.
import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { api, fetchCsrfCookie } from '../api'
import type { User } from '../types'

type AuthState = {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<User>
  logout: () => Promise<void>
  setUser: (user: User | null) => void
  notice: string            // one-time message shown on the login page, e.g. after logging out
  clearNotice: () => void
}

const AuthContext = createContext<AuthState | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [notice, setNotice] = useState('')

  useEffect(() => {
    // On first load: get the CSRF cookie, then ask the server who is logged in.
    fetchCsrfCookie()
      .then(() => api<{ user: User | null }>('/api/auth/me/'))
      .then((data) => setUser(data.user))
      .catch(() => setUser(null))
      .finally(() => setLoading(false))
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    const data = await api<{ user: User }>('/api/auth/login/', { method: 'POST', body: { email, password } })
    setUser(data.user)
    setNotice('')
    return data.user
  }, [])

  const logout = useCallback(async () => {
    await api('/api/auth/logout/', { method: 'POST' }).catch(() => undefined)
    setNotice('You have been logged out.')
    setUser(null)
  }, [])

  const clearNotice = useCallback(() => setNotice(''), [])

  return <AuthContext.Provider value={{ user, loading, login, logout, setUser, notice, clearNotice }}>{children}</AuthContext.Provider>
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth(): AuthState {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>')
  return ctx
}

// Where each role goes after logging in (UC-02 step 6).
// eslint-disable-next-line react-refresh/only-export-components
export function homePathFor(user: User): string {
  if (user.must_change_password) return '/change-password'
  if (user.role === 'ADMIN') return '/admin'
  if (user.role === 'OFFICER') return '/officer'
  return '/citizen'
}
