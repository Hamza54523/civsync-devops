// UC-04 Change Password (also forced for officers who still have a temporary password)
import { useState } from 'react'
import type { ChangeEvent, FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, ApiError } from '../../services/http'
import type { FieldErrors } from '../../services/http'
import { homePathFor, useAuth } from '../../auth/AuthContext'
import Layout from '../../components/Layout'
import { Alert, Button, Field } from '../../components/ui'
import type { User } from '../../types'

const empty = { current_password: '', new_password: '', confirm_password: '' }

export default function ChangePasswordPage() {
  const { user, setUser } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState(empty)
  const [errors, setErrors] = useState<FieldErrors>({})
  const [message, setMessage] = useState<{ kind: 'error' | 'success'; text: string } | null>(null)
  const [busy, setBusy] = useState(false)
  const forced = user?.must_change_password

  const update = (e: ChangeEvent<HTMLInputElement>) => setForm({ ...form, [e.target.name]: e.target.value })

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setErrors({}); setMessage(null); setBusy(true)
    try {
      const data = await api<{ detail: string; user: User }>('/api/auth/password-change/', { method: 'POST', body: form })
      setUser(data.user)
      setForm(empty)
      if (forced) navigate(homePathFor(data.user), { replace: true })
      else setMessage({ kind: 'success', text: data.detail })
    } catch (err) {
      if (err instanceof ApiError) { setErrors(err.fieldErrors); setMessage({ kind: 'error', text: err.message }) }
      else setMessage({ kind: 'error', text: 'Could not reach the server.' })
    } finally {
      setBusy(false)
    }
  }

  return (
    <Layout title="Change password">
      <div className="max-w-md rounded-lg border border-slate-200 bg-white p-6">
        {forced && <div className="mb-4"><Alert kind="info">You are using a temporary password. Please set your own password to continue.</Alert></div>}
        <form onSubmit={handleSubmit} className="space-y-4" noValidate>
          {message && <Alert kind={message.kind}>{message.text}</Alert>}
          <Field label="Current password" name="current_password" type="password" autoComplete="current-password" value={form.current_password} onChange={update} errors={errors.current_password} />
          <Field label="New password" name="new_password" type="password" autoComplete="new-password" value={form.new_password} onChange={update} errors={errors.new_password} />
          <Field label="Confirm new password" name="confirm_password" type="password" autoComplete="new-password" value={form.confirm_password} onChange={update} errors={errors.confirm_password} />
          <Button type="submit" busy={busy}>Change password</Button>
        </form>
      </div>
    </Layout>
  )
}
