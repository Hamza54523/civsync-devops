// UC-01 (continued): verify the email address with the 6-digit one-time code (FR-36, proposed).
import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { authApi } from '../../services/authApi'
import { ApiError } from '../../services/http'
import type { FieldErrors } from '../../services/http'
import { Alert, AuthCard, Button, Field } from '../../components/ui'

const COOLDOWN = 60   // seconds; the server enforces the same limit

export default function VerifyEmailPage() {
  const navigate = useNavigate()
  const state = (useLocation().state as { email?: string; message?: string } | null) ?? {}
  const [email, setEmail] = useState(state.email ?? '')
  const [code, setCode] = useState('')
  const [errors, setErrors] = useState<FieldErrors>({})
  const [message, setMessage] = useState<{ kind: 'error' | 'success' | 'info'; text: string } | null>(
    state.message ? { kind: 'info', text: state.message } : null)
  const [busy, setBusy] = useState(false)
  const [wait, setWait] = useState(state.email ? COOLDOWN : 0)

  useEffect(() => {
    if (wait <= 0) return
    const t = setTimeout(() => setWait(wait - 1), 1000)
    return () => clearTimeout(t)
  }, [wait])

  async function verify(e: FormEvent) {
    e.preventDefault()
    setErrors({}); setMessage(null); setBusy(true)
    try {
      const data = await authApi.verifyEmail(email, code)
      navigate('/login', { replace: true, state: { message: data.detail } })
    } catch (err) {
      if (err instanceof ApiError) { setErrors(err.fieldErrors); setMessage({ kind: 'error', text: err.message }) }
      else setMessage({ kind: 'error', text: 'Could not reach the server.' })
    } finally {
      setBusy(false)
    }
  }

  async function resend() {
    setMessage(null)
    try {
      const data = await authApi.resendCode(email)
      setMessage({ kind: 'success', text: data.detail })
      setWait(COOLDOWN)
    } catch (err) {
      setMessage({ kind: 'error', text: err instanceof ApiError ? err.message : 'Could not reach the server.' })
    }
  }

  return (
    <AuthCard title="Verify your email" subtitle="Enter the 6-digit code we sent to your email address. It expires in 10 minutes.">
      <form onSubmit={verify} className="space-y-4" noValidate>
        {message && <Alert kind={message.kind}>{message.text}</Alert>}
        <Field label="Email address" name="email" type="email" autoComplete="email" value={email}
               onChange={(e) => setEmail(e.target.value)} errors={errors.email} />
        <Field label="Verification code" name="code" inputMode="numeric" autoComplete="one-time-code" maxLength={6}
               placeholder="123456" value={code} onChange={(e) => setCode(e.target.value.replace(/\D/g, ''))} errors={errors.code} />
        <Button type="submit" busy={busy} disabled={code.length !== 6 || !email}>Verify email</Button>
      </form>
      <div className="mt-4 flex items-center justify-between text-sm">
        <button type="button" onClick={resend} disabled={wait > 0 || !email}
                className="text-blue-700 hover:underline disabled:text-slate-400 disabled:no-underline">
          {wait > 0 ? `Send a new code in ${wait}s` : 'Send a new code'}
        </button>
        <Link to="/login" className="text-blue-700 hover:underline">Back to log in</Link>
      </div>
    </AuthCard>
  )
}
