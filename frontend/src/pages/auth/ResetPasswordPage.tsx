// UC-03 Reset Forgotten Password — steps 6 to 10 (the link from the email opens this page)
import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api, ApiError } from '../../services/http'
import type { FieldErrors } from '../../services/http'
import { Alert, AuthCard, Button, Field } from '../../components/ui'

export default function ResetPasswordPage() {
  const { uid = '', token = '' } = useParams()
  const navigate = useNavigate()
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [errors, setErrors] = useState<FieldErrors>({})
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setErrors({}); setMessage(''); setBusy(true)
    try {
      await api('/api/auth/password-reset/confirm/', { method: 'POST', body: { uid, token, new_password: password, confirm_password: confirm } })
      navigate('/login', { replace: true, state: { message: 'Your password has been reset. You can now log in.' } })
    } catch (err) {
      if (err instanceof ApiError) { setErrors(err.fieldErrors); setMessage(err.message) }
      else setMessage('Could not reach the server.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthCard title="Set a new password">
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        {message && <Alert kind="error">{message}</Alert>}
        <Field label="New password" name="new_password" type="password" autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} errors={errors.new_password} />
        <Field label="Confirm new password" name="confirm_password" type="password" autoComplete="new-password" value={confirm} onChange={(e) => setConfirm(e.target.value)} errors={errors.confirm_password} />
        <Button type="submit" busy={busy}>Save new password</Button>
      </form>
      <p className="mt-5 text-center text-sm"><Link to="/forgot-password" className="text-blue-700 hover:underline">Request a new link</Link></p>
    </AuthCard>
  )
}
