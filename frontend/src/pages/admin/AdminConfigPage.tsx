// WBS 5.2 Configuration (System Administrator): FR-29 departments, FR-31 categories and subcategories,
// FR-32 service areas, FR-33 responsibility rules. One tab per kind; the same table + form for all.
import { useCallback, useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import Layout from '../../components/Layout'
import { Alert, Field, Select, SmallButton } from '../../components/ui'
import { configApi } from '../../services/catalogApi'
import { ApiError } from '../../services/http'
import type { FieldErrors } from '../../services/http'
import type { Category, ConfigKind, Department, ServiceArea } from '../../types'

type Row = Record<string, unknown> & { id: number; is_active: boolean }
type FieldDef = { name: string; label: string; options?: 'categories' | 'service-areas' | 'departments' | 'responsibility'; required?: boolean }

const TABS: { kind: ConfigKind; label: string; one: string; fields: FieldDef[]; columns: [string, string][]; help: string }[] = [
  { kind: 'departments', label: 'Departments', one: 'department', help: 'Departments that resolve problems. Helplines only if officially verified.',
    fields: [{ name: 'name', label: 'Name', required: true }, { name: 'short_name', label: 'Short name' },
      { name: 'helpline', label: 'Helpline' }, { name: 'website', label: 'Website' }, { name: 'description', label: 'Description' }],
    columns: [['name', 'Name'], ['short_name', 'Short'], ['helpline', 'Helpline']] },
  { kind: 'categories', label: 'Categories', one: 'category', help: 'Types of civic problem citizens can report.',
    fields: [{ name: 'name', label: 'Name', required: true }, { name: 'description', label: 'Short description for citizens' }],
    columns: [['name', 'Name'], ['description', 'Description']] },
  { kind: 'subcategories', label: 'Subcategories', one: 'subcategory', help: 'More specific problem types inside a category.',
    fields: [{ name: 'category', label: 'Category', options: 'categories', required: true }, { name: 'name', label: 'Name', required: true },
      { name: 'description', label: 'Description' }],
    columns: [['category_name', 'Category'], ['name', 'Name']] },
  { kind: 'service-areas', label: 'Service areas', one: 'service area', help: 'Administrative areas used to decide responsibility.',
    fields: [{ name: 'name', label: 'Name', required: true }, { name: 'description', label: 'Description' }],
    columns: [['name', 'Name'], ['description', 'Description']] },
  { kind: 'rules', label: 'Responsibility rules', one: 'responsibility rule', help: 'For each category and area: one primary department and any supporting departments.',
    fields: [{ name: 'category', label: 'Category', options: 'categories', required: true },
      { name: 'service_area', label: 'Service area', options: 'service-areas', required: true },
      { name: 'department', label: 'Department', options: 'departments', required: true },
      { name: 'responsibility', label: 'Responsibility', options: 'responsibility', required: true }, { name: 'notes', label: 'Notes' }],
    columns: [['category_name', 'Category'], ['service_area_name', 'Area'], ['department_name', 'Department'], ['responsibility_display', 'Role']] },
]

export default function AdminConfigPage() {
  const [tab, setTab] = useState(TABS[0])
  const [rows, setRows] = useState<Row[]>([])
  const [lookups, setLookups] = useState<{ categories: Category[]; 'service-areas': ServiceArea[]; departments: Department[] }>(
    { categories: [], 'service-areas': [], departments: [] })
  const [editing, setEditing] = useState<Row | 'new' | null>(null)
  const [form, setForm] = useState<Record<string, string>>({})
  const [errors, setErrors] = useState<FieldErrors>({})
  const [message, setMessage] = useState<{ kind: 'error' | 'success'; text: string } | null>(null)

  const load = useCallback(async () => {
    const [list, categories, areas, departments] = await Promise.all([
      configApi.list<Row>(tab.kind), configApi.list<Category>('categories'),
      configApi.list<ServiceArea>('service-areas'), configApi.list<Department>('departments')])
    setRows(list)
    setLookups({ categories: categories.filter((c) => c.is_active), 'service-areas': areas.filter((a) => a.is_active),
      departments: departments.filter((d) => d.is_active) })
  }, [tab])

  useEffect(() => { load().catch(() => setMessage({ kind: 'error', text: 'Could not load the configuration.' })) }, [load])

  function switchTab(t: typeof TABS[number]) { setTab(t); setEditing(null); setMessage(null); setErrors({}) }
  function open(row: Row | 'new') {
    setEditing(row); setErrors({}); setMessage(null)
    setForm(Object.fromEntries(tab.fields.map((f) => [f.name, row === 'new' ? (f.name === 'responsibility' ? 'PRIMARY' : '') : String(row[f.name] ?? '')])))
  }

  async function save(e: FormEvent) {
    e.preventDefault()
    setErrors({})
    const body: Record<string, unknown> = {}
    tab.fields.forEach((f) => { body[f.name] = f.options && f.options !== 'responsibility' ? (form[f.name] ? Number(form[f.name]) : null) : form[f.name] })
    try {
      if (editing === 'new') await configApi.create(tab.kind, body)
      else if (editing) await configApi.update(tab.kind, editing.id, body)
      setMessage({ kind: 'success', text: 'Saved.' }); setEditing(null); await load()
    } catch (err) {
      if (err instanceof ApiError) setErrors(err.fieldErrors)
      setMessage({ kind: 'error', text: err instanceof ApiError ? err.message : 'Could not reach the server.' })
    }
  }

  async function run(action: () => Promise<unknown>, done: string) {
    setMessage(null)
    try { await action(); setMessage({ kind: 'success', text: done }); await load() }
    catch (err) { setMessage({ kind: 'error', text: err instanceof ApiError ? Object.values(err.fieldErrors)[0]?.[0] ?? err.message : 'Could not reach the server.' }) }
  }

  const optionsFor = (f: FieldDef) => f.options === 'responsibility'
    ? [['PRIMARY', 'Primary'], ['SUPPORTING', 'Supporting']]
    : lookups[f.options!].map((o) => [String(o.id), o.name])

  return (
    <Layout title="Configuration">
      <div className="mb-4 flex flex-wrap gap-2" role="tablist">
        {TABS.map((t) => (
          <button key={t.kind} role="tab" aria-selected={t.kind === tab.kind} onClick={() => switchTab(t)}
                  className={`rounded-md px-3 py-1.5 text-sm ${t.kind === tab.kind ? 'bg-blue-700 text-white' : 'border border-slate-300 bg-white hover:bg-slate-100'}`}>
            {t.label}
          </button>
        ))}
      </div>
      <div className="mb-4 flex items-center justify-between gap-4">
        <p className="text-sm text-slate-600">{tab.help}</p>
        {!editing && <SmallButton tone="primary" onClick={() => open('new')}>Add</SmallButton>}
      </div>
      {message && <div className="mb-4"><Alert kind={message.kind}>{message.text}</Alert></div>}

      {editing && (
        <form onSubmit={save} className="mb-6 grid gap-4 rounded-lg border border-slate-200 bg-white p-5 sm:grid-cols-2" noValidate>
          <h2 className="font-semibold sm:col-span-2">{editing === 'new' ? `Add ${tab.one}` : `Edit ${tab.one}`}</h2>
          {tab.fields.map((f) => f.options ? (
            <Select key={f.name} label={f.label} name={f.name} value={form[f.name]} errors={errors[f.name]}
                    onChange={(e) => setForm({ ...form, [f.name]: e.target.value })}>
              {f.options !== 'responsibility' && <option value="">Choose…</option>}
              {optionsFor(f).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </Select>
          ) : (
            <Field key={f.name} label={f.label} name={f.name} value={form[f.name]} errors={errors[f.name]}
                   onChange={(e) => setForm({ ...form, [f.name]: e.target.value })} />
          ))}
          <div className="flex gap-2 sm:col-span-2">
            <SmallButton tone="primary" type="submit">Save</SmallButton>
            <SmallButton type="button" onClick={() => setEditing(null)}>Cancel</SmallButton>
          </div>
        </form>
      )}

      <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-slate-600">
            <tr>{tab.columns.map(([, l]) => <th key={l} className="px-4 py-2">{l}</th>)}<th className="px-4 py-2">Status</th><th className="px-4 py-2" /></tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id} className={`border-t border-slate-100 ${r.is_active ? '' : 'text-slate-400'}`}>
                {tab.columns.map(([k]) => <td key={k} className="px-4 py-2">{String(r[k] ?? '')}</td>)}
                <td className="px-4 py-2">{r.is_active ? 'Active' : 'Inactive'}</td>
                <td className="whitespace-nowrap px-4 py-2 text-right">
                  <span className="inline-flex gap-2">
                    <SmallButton onClick={() => open(r)}>Edit</SmallButton>
                    <SmallButton tone={r.is_active ? 'danger' : 'plain'}
                                 onClick={() => run(() => configApi.update(tab.kind, r.id, { is_active: !r.is_active }), r.is_active ? 'Deactivated.' : 'Activated.')}>
                      {r.is_active ? 'Deactivate' : 'Activate'}
                    </SmallButton>
                    {tab.kind === 'rules' && <SmallButton tone="danger" onClick={() => run(() => configApi.remove('rules', r.id), 'Rule deleted.')}>Delete</SmallButton>}
                  </span>
                </td>
              </tr>
            ))}
            {rows.length === 0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={tab.columns.length + 2}>Nothing here yet.</td></tr>}
          </tbody>
        </table>
      </div>
    </Layout>
  )
}
