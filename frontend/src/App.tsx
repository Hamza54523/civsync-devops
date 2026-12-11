// LAYER 1 (Presentation): every screen of the app and which role may open it.
// The Django API checks the same rules again; these guards only stop users opening the wrong screen.
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider, homePathFor, useAuth } from './auth/AuthContext'
import RequireAuth from './auth/RequireAuth'
import AdminConfigPage from './pages/admin/AdminConfigPage'
import AdminHome from './pages/admin/AdminHome'
import AdminOfficersPage from './pages/admin/AdminOfficersPage'
import ChangePasswordPage from './pages/auth/ChangePasswordPage'
import ForgotPasswordPage from './pages/auth/ForgotPasswordPage'
import LoginPage from './pages/auth/LoginPage'
import RegisterPage from './pages/auth/RegisterPage'
import ResetPasswordPage from './pages/auth/ResetPasswordPage'
import VerifyEmailPage from './pages/auth/VerifyEmailPage'
import CitizenHome from './pages/citizen/CitizenHome'
import MyReportsPage from './pages/citizen/MyReportsPage'
import ReportDetailPage from './pages/citizen/ReportDetailPage'
import SubmitReportPage from './pages/citizen/SubmitReportPage'
import OfficerHome from './pages/officer/OfficerHome'

function HomeRedirect() {
  const { user, loading } = useAuth()
  if (loading) return <p className="p-8 text-slate-500">Loading…</p>
  return <Navigate to={user ? homePathFor(user) : '/login'} replace />
}

const citizen = (page: React.ReactNode) => <RequireAuth roles={['CITIZEN']}>{page}</RequireAuth>
const admin = (page: React.ReactNode) => <RequireAuth roles={['ADMIN']}>{page}</RequireAuth>

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public pages — WBS 5.1 */}
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/verify-email" element={<VerifyEmailPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/reset-password/:uid/:token" element={<ResetPasswordPage />} />

          {/* Any logged-in user */}
          <Route path="/change-password" element={<RequireAuth><ChangePasswordPage /></RequireAuth>} />

          {/* Citizen — WBS 5.3 */}
          <Route path="/citizen" element={citizen(<CitizenHome />)} />
          <Route path="/citizen/reports/new" element={citizen(<SubmitReportPage />)} />
          <Route path="/citizen/reports" element={citizen(<MyReportsPage />)} />
          <Route path="/citizen/reports/:id" element={citizen(<ReportDetailPage />)} />

          {/* Department officer — WBS 5.5 (later) */}
          <Route path="/officer" element={<RequireAuth roles={['OFFICER']}><OfficerHome /></RequireAuth>} />

          {/* System administrator — WBS 5.1 officers, WBS 5.2 configuration */}
          <Route path="/admin" element={admin(<AdminHome />)} />
          <Route path="/admin/officers" element={admin(<AdminOfficersPage />)} />
          <Route path="/admin/configuration" element={admin(<AdminConfigPage />)} />

          <Route path="*" element={<HomeRedirect />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
