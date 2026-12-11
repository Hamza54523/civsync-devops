// UC-03 Reset Forgotten Password — steps 1 to 4 (request the link)
import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { api, ApiError } from '../../services/http'
import { Alert, AuthCard, Button, Field } from '../../components/ui'

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const [sent, setSent] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError(''); setBusy(true)
    try {
      const data = await api<{ detail: string }>('/api/auth/password-reset/', { method: 'POST', body: { email } })
      setSent(data.detail) // same message whether or not the email is registered
    } catch (err) {
      setError(err instanceof ApiError ? (err.fieldErrors.email?.[0] ?? err.message) : 'Could not reach the server.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthCard title="Forgot your password?" subtitle="Enter your registered email and we will send you a reset link.">
      {sent ? (
        <Alert kind="success">{sent}</Alert>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-4" noValidate>
          {error && <Alert kind="error">{error}</Alert>}
          <Field label="Email address" name="email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <Button type="submit" busy={busy}>Send reset link</Button>
        </form>
      )}
      <p className="mt-5 text-center text-sm"><Link to="/login" className="text-blue-700 hover:underline">Back to log in</Link></p>
    </AuthCard>
  )
}
