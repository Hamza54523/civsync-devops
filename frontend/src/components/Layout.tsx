// Page frame for logged-in users: header with name, role, the role's menu, change password and log out.
import { Link, NavLink, useNavigate } from 'react-router-dom'
import type { ReactNode } from 'react'
import { useAuth } from '../auth/AuthContext'
import { EmergencyNotice } from './ui'

const MENUS = {
  CITIZEN: [['/citizen', 'Home'], ['/citizen/reports/new', 'Report a problem'], ['/citizen/reports', 'My reports']],
  OFFICER: [['/officer', 'Home']],
  ADMIN: [['/admin', 'Home'], ['/admin/officers', 'Officers'], ['/admin/configuration', 'Configuration']],
} as const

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
        {user && (
          <nav className="mx-auto flex max-w-5xl gap-1 px-4 pb-2 text-sm" aria-label="Main menu">
            {MENUS[user.role].map(([to, label]) => (
              <NavLink key={to} to={to} end
                       className={({ isActive }) => `rounded-md px-3 py-1.5 ${isActive ? 'bg-blue-50 font-medium text-blue-800' : 'text-slate-600 hover:bg-slate-100'}`}>
                {label}
              </NavLink>
            ))}
          </nav>
        )}
      </header>
      <main className="mx-auto max-w-5xl px-4 py-8">
        <h1 className="text-2xl font-semibold text-slate-900">{title}</h1>
        <div className="mt-6">{children}</div>
        <EmergencyNotice />
      </main>
    </div>
  )
}
