// Page frame for logged-in users: header with name, role, change password and log out.
import { Link, useNavigate } from 'react-router-dom'
import type { ReactNode } from 'react'
import { useAuth } from '../auth/AuthContext'
import { EmergencyNotice } from './ui'

export default function Layout({ title, children }: { title: string; children: ReactNode }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <Link to="/" className="text-lg font-bold text-blue-900">CivSync</Link>
          {user && (
            <div className="flex flex-wrap items-center gap-4 text-sm">
              <span className="text-slate-700">
                {user.full_name} · <span className="font-medium">{user.role_display}</span>
                {user.department_name && <> · {user.department_name}</>}
              </span>
              <Link to="/change-password" className="text-blue-700 hover:underline">Change password</Link>
              <button onClick={handleLogout} className="rounded-md border border-slate-300 px-3 py-1 hover:bg-slate-100">Log out</button>
            </div>
          )}
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-4 py-8">
        <h1 className="text-2xl font-semibold text-slate-900">{title}</h1>
        <div className="mt-6">{children}</div>
        <EmergencyNotice />
      </main>
    </div>
  )
}
