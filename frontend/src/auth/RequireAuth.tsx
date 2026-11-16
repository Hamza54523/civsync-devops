// Route guard: only lets the page open if the user is logged in with an allowed role.
// This is a convenience for the user — the Django API enforces the same rules (NFR-01).
import { Navigate, useLocation } from 'react-router-dom'
import type { ReactNode } from 'react'
import { homePathFor, useAuth } from './AuthContext'
import type { Role } from '../types'

export default function RequireAuth({ roles, children }: { roles?: Role[]; children: ReactNode }) {
  const { user, loading } = useAuth()
  const location = useLocation()

  if (loading) return <p className="p-8 text-slate-500">Loading…</p>
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  // An officer with a temporary password must change it before using anything else.
  if (user.must_change_password && location.pathname !== '/change-password') return <Navigate to="/change-password" replace />
  if (roles && !roles.includes(user.role)) return <Navigate to={homePathFor(user)} replace />
  return <>{children}</>
}
