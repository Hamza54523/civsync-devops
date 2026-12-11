// UC-02 Log In
import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { ApiError } from '../../services/http'
import { homePathFor, useAuth } from '../../auth/AuthContext'
import { Alert, AuthCard, Button, Field } from '../../components/ui'

export default function LoginPage() {
  const { user, login, notice: authNotice } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  // A message passed by the previous page (e.g. "Account created") or by logging out.
  const notice = (location.state as { message?: string } | null)?.message || authNotice
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to={homePathFor(user)} replace />

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError(''); setBusy(true)
    try {
      const loggedIn = await login(email, password)
      navigate(homePathFor(loggedIn), { replace: true })
    } catch (err) {
      if (err instanceof ApiError && err.code === 'email_not_verified') {
        navigate('/verify-email', { state: { email, message: err.message } })   // UC-02 alternative flow 4b
        return
      }
      setError(err instanceof ApiError ? err.message : 'Could not reach the server.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthCard title="Log in" subtitle="Citizens, department officers and administrators log in here.">
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        {notice && !error && <Alert kind="success">{notice}</Alert>}
        {error && <Alert kind="error">{error}</Alert>}
        <Field label="Email address" name="email" type="email" autoComplete="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
        <Field label="Password" name="password" type="password" autoComplete="current-password" required value={password} onChange={(e) => setPassword(e.target.value)} />
        <div className="text-right text-sm">
          <Link to="/forgot-password" className="text-blue-700 hover:underline">Forgot password?</Link>
        </div>
        <Button type="submit" busy={busy}>Log in</Button>
      </form>
      <p className="mt-5 text-center text-sm text-slate-600">
        New citizen? <Link to="/register" className="font-medium text-blue-700 hover:underline">Create an account</Link>
      </p>
    </AuthCard>
  )
}
