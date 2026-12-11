// UC-01 Register Account (citizens only). After registering, the citizen verifies the email with a code.
import { useState } from 'react'
import type { ChangeEvent, FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { authApi } from '../../services/authApi'
import { ApiError } from '../../services/http'
import type { FieldErrors } from '../../services/http'
import { Alert, AuthCard, Button, Field } from '../../components/ui'

const empty = { full_name: '', email: '', phone: '', password: '', confirm_password: '' }

export default function RegisterPage() {
  const navigate = useNavigate()
  const [form, setForm] = useState(empty)
  const [errors, setErrors] = useState<FieldErrors>({})
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  const update = (e: ChangeEvent<HTMLInputElement>) => setForm({ ...form, [e.target.name]: e.target.value })

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setErrors({}); setMessage(''); setBusy(true)
    try {
      const data = await authApi.register(form)
      navigate('/verify-email', { replace: true, state: { email: data.email, message: data.detail } })
    } catch (err) {
      if (err instanceof ApiError) { setErrors(err.fieldErrors); setMessage(err.message) }
      else setMessage('Could not reach the server.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthCard title="Create a citizen account" subtitle="Report civic problems and follow their progress.">
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        {message && <Alert kind="error">{message}</Alert>}
        <Field label="Full name" name="full_name" autoComplete="name" value={form.full_name} onChange={update} errors={errors.full_name} />
        <Field label="Email address" name="email" type="email" autoComplete="email" value={form.email} onChange={update} errors={errors.email} />
        <Field label="Mobile number" name="phone" type="tel" placeholder="03001234567" autoComplete="tel" value={form.phone} onChange={update} errors={errors.phone} />
        <Field label="Password" name="password" type="password" autoComplete="new-password" value={form.password} onChange={update} errors={errors.password} />
        <p className="-mt-2 text-xs text-slate-500">At least 8 characters, not a common password and not only numbers.</p>
        <Field label="Confirm password" name="confirm_password" type="password" autoComplete="new-password" value={form.confirm_password} onChange={update} errors={errors.confirm_password} />
        <Button type="submit" busy={busy}>Create account</Button>
      </form>
      <p className="mt-5 text-center text-sm text-slate-600">
        Already registered? <Link to="/login" className="font-medium text-blue-700 hover:underline">Log in</Link>
      </p>
    </AuthCard>
  )
}
