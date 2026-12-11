// UC-05 Manage Department Officer Accounts (System Administrator only)
import { useEffect, useState } from 'react'
import type { ChangeEvent, FormEvent } from 'react'
import { api, ApiError } from '../../services/http'
import type { FieldErrors } from '../../services/http'
import Layout from '../../components/Layout'
import { Alert, Button, Field } from '../../components/ui'
import type { Department, Officer } from '../../types'

type FormState = { full_name: string; email: string; phone: string; department: string; temporary_password: string }
const emptyForm: FormState = { full_name: '', email: '', phone: '', department: '', temporary_password: '' }

export default function AdminOfficersPage() {
  const [officers, setOfficers] = useState<Officer[]>([])
  const [departments, setDepartments] = useState<Department[]>([])
  const [editing, setEditing] = useState<Officer | 'new' | null>(null)
  const [form, setForm] = useState<FormState>(emptyForm)
  const [errors, setErrors] = useState<FieldErrors>({})
  const [message, setMessage] = useState<{ kind: 'error' | 'success'; text: string } | null>(null)
  const [confirmId, setConfirmId] = useState<number | null>(null)
  const [busy, setBusy] = useState(false)

  const load = () =>
    Promise.all([api<Officer[]>('/api/admin/officers/'), api<Department[]>('/api/catalog/departments/')])
      .then(([o, d]) => { setOfficers(o); setDepartments(d) })
      .catch(() => setMessage({ kind: 'error', text: 'Could not load officers.' }))

  useEffect(() => { load() }, [])

  function openNew() { setEditing('new'); setForm(emptyForm); setErrors({}); setMessage(null) }
  function openEdit(o: Officer) {
    setEditing(o); setErrors({}); setMessage(null)
    setForm({ full_name: o.full_name, email: o.email, phone: o.phone, department: String(o.department), temporary_password: '' })
  }
  const update = (e: ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setForm({ ...form, [e.target.name]: e.target.value })

  async function save(e: FormEvent) {
    e.preventDefault()
    setErrors({}); setBusy(true)
    const body: Record<string, unknown> = { full_name: form.full_name, email: form.email, phone: form.phone,
      department: form.department ? Number(form.department) : null }
    if (editing === 'new') body.temporary_password = form.temporary_password
    try {
      if (editing === 'new') await api('/api/admin/officers/', { method: 'POST', body })
      else if (editing) await api(`/api/admin/officers/${editing.id}/`, { method: 'PATCH', body })
      setMessage({ kind: 'success', text: editing === 'new'
        ? 'Officer account created. Give the temporary password to the officer; they must change it at first login.'
        : 'Officer details saved.' })
      setEditing(null)
      await load()
    } catch (err) {
      if (err instanceof ApiError) setErrors(err.fieldErrors)
      setMessage({ kind: 'error', text: err instanceof ApiError ? err.message : 'Could not reach the server.' })
    } finally {
      setBusy(false)
    }
  }

  async function setActive(o: Officer, active: boolean) {
    setConfirmId(null)
    try {
      await api(`/api/admin/officers/${o.id}/${active ? 'activate' : 'deactivate'}/`, { method: 'POST' })
      setMessage({ kind: 'success', text: `${o.full_name} has been ${active ? 'reactivated' : 'deactivated'}.` })
      await load()
    } catch (err) {
      setMessage({ kind: 'error', text: err instanceof ApiError ? err.message : 'Could not reach the server.' })
    }
  }

  return (
    <Layout title="Officer accounts">
      <div className="mb-4 flex items-center justify-between gap-4">
        <p className="text-sm text-slate-600">Department officers can only see and update their own department's tasks.</p>
        {!editing && <button onClick={openNew} className="rounded-md bg-blue-700 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800">Add officer</button>}
      </div>
      {message && <div className="mb-4"><Alert kind={message.kind}>{message.text}</Alert></div>}

      {editing && (
        <form onSubmit={save} className="mb-6 grid gap-4 rounded-lg border border-slate-200 bg-white p-5 sm:grid-cols-2" noValidate>
          <h2 className="font-semibold sm:col-span-2">{editing === 'new' ? 'Add officer' : `Edit ${editing.full_name}`}</h2>
          <Field label="Full name" name="full_name" value={form.full_name} onChange={update} errors={errors.full_name} />
          <Field label="Email address" name="email" type="email" value={form.email} onChange={update} errors={errors.email} />
          <Field label="Mobile number" name="phone" type="tel" placeholder="03001234567" value={form.phone} onChange={update} errors={errors.phone} />
          <div>
            <label htmlFor="field-department" className="block text-sm font-medium text-slate-700">Department</label>
            <select id="field-department" name="department" value={form.department} onChange={update}
              className={`mt-1 block w-full rounded-md border px-3 py-2 text-sm ${errors.department ? 'border-red-500' : 'border-slate-300'}`}>
              <option value="">Select a department…</option>
              {departments.map((d) => <option key={d.id} value={d.id}>{d.name}{d.short_name ? ` (${d.short_name})` : ''}</option>)}
            </select>
            {errors.department?.map((e) => <p key={e} className="mt-1 text-sm text-red-600">{e}</p>)}
          </div>
          {editing === 'new' && (
            <Field label="Temporary password" name="temporary_password" type="text" autoComplete="off" value={form.temporary_password} onChange={update} errors={errors.temporary_password} />
          )}
          <div className="flex gap-3 sm:col-span-2">
            <div className="w-40"><Button type="submit" busy={busy}>Save</Button></div>
            <button type="button" onClick={() => setEditing(null)} className="rounded-md border border-slate-300 px-4 py-2 text-sm hover:bg-slate-100">Cancel</button>
          </div>
        </form>
      )}

      <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-100 text-slate-700">
            <tr><th className="px-4 py-2">Name</th><th className="px-4 py-2">Email</th><th className="px-4 py-2">Department</th><th className="px-4 py-2">Status</th><th className="px-4 py-2">Actions</th></tr>
          </thead>
          <tbody>
            {officers.length === 0 && <tr><td colSpan={5} className="px-4 py-6 text-center text-slate-500">No officers yet.</td></tr>}
            {officers.map((o) => (
              <tr key={o.id} className="border-t border-slate-100">
                <td className="px-4 py-2 font-medium">{o.full_name}</td>
                <td className="px-4 py-2">{o.email}</td>
                <td className="px-4 py-2">{o.department_name}</td>
                <td className="px-4 py-2">
                  <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${o.is_active ? 'bg-green-100 text-green-800' : 'bg-slate-200 text-slate-700'}`}>
                    {o.is_active ? 'Active' : 'Deactivated'}
                  </span>
                  {o.must_change_password && o.is_active && <span className="ml-2 text-xs text-amber-700">temporary password</span>}
                </td>
                <td className="px-4 py-2">
                  {confirmId === o.id ? (
                    <span className="flex items-center gap-2">
                      <span>Deactivate?</span>
                      <button onClick={() => setActive(o, false)} className="font-medium text-red-700 hover:underline">Yes</button>
                      <button onClick={() => setConfirmId(null)} className="hover:underline">Cancel</button>
                    </span>
                  ) : (
                    <span className="flex gap-3">
                      <button onClick={() => openEdit(o)} className="text-blue-700 hover:underline">Edit</button>
                      {o.is_active
                        ? <button onClick={() => setConfirmId(o.id)} className="text-red-700 hover:underline">Deactivate</button>
                        : <button onClick={() => setActive(o, true)} className="text-green-700 hover:underline">Reactivate</button>}
                    </span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Layout>
  )
}
