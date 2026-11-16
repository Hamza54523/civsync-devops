// All pages of the app and who may open them.
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider, homePathFor, useAuth } from './auth/AuthContext'
import RequireAuth from './auth/RequireAuth'
import AdminOfficersPage from './pages/AdminOfficersPage'
import ChangePasswordPage from './pages/ChangePasswordPage'
import ForgotPasswordPage from './pages/ForgotPasswordPage'
import { AdminHome, CitizenHome, OfficerHome } from './pages/HomePages'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ResetPasswordPage from './pages/ResetPasswordPage'

function HomeRedirect() {
  const { user, loading } = useAuth()
  if (loading) return <p className="p-8 text-slate-500">Loading…</p>
  return <Navigate to={user ? homePathFor(user) : '/login'} replace />
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public pages */}
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/reset-password/:uid/:token" element={<ResetPasswordPage />} />

          {/* Any logged-in user */}
          <Route path="/change-password" element={<RequireAuth><ChangePasswordPage /></RequireAuth>} />

          {/* One home per role */}
          <Route path="/citizen" element={<RequireAuth roles={['CITIZEN']}><CitizenHome /></RequireAuth>} />
          <Route path="/officer" element={<RequireAuth roles={['OFFICER']}><OfficerHome /></RequireAuth>} />
          <Route path="/admin" element={<RequireAuth roles={['ADMIN']}><AdminHome /></RequireAuth>} />
          <Route path="/admin/officers" element={<RequireAuth roles={['ADMIN']}><AdminOfficersPage /></RequireAuth>} />

          <Route path="*" element={<HomeRedirect />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
