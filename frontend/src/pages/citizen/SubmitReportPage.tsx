// Submit a report (FR-07 category + description, FR-08 location, FR-09 reference) with evidence photos.
// FR-06: once a category and area are chosen, the configured responsible departments are shown.
import { useEffect, useMemo, useState } from 'react'
import type { ChangeEvent, FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import Layout from '../../components/Layout'
import { MapPicker } from '../../components/MapPicker'
import { insideServiceArea } from '../../utils/geo'
import type { Point } from '../../utils/geo'
import { Alert, Button, Field, Select, TextArea } from '../../components/ui'
import { catalogApi } from '../../services/catalogApi'
import { ApiError } from '../../services/http'
import type { FieldErrors } from '../../services/http'
import { reportsApi } from '../../services/reportsApi'
import type { Category, ResponsibleDepartments, ServiceArea } from '../../types'

const MAX_PHOTOS = 3
const MAX_BYTES = 5 * 1024 * 1024
const TYPES = ['image/jpeg', 'image/png', 'image/webp']

export default function SubmitReportPage() {
  const navigate = useNavigate()
  const [categories, setCategories] = useState<Category[]>([])
  const [areas, setAreas] = useState<ServiceArea[]>([])
  const [form, setForm] = useState({ category: '', subcategory: '', service_area: '', description: '', location_note: '' })
  const [point, setPoint] = useState<Point | null>(null)
  const [photos, setPhotos] = useState<File[]>([])
  const [info, setInfo] = useState<ResponsibleDepartments | null>(null)
  const [errors, setErrors] = useState<FieldErrors>({})
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    Promise.all([catalogApi.categories(), catalogApi.serviceAreas()])
      .then(([c, a]) => { setCategories(c); setAreas(a) })
      .catch(() => setMessage('Could not load categories. Please refresh the page.'))
  }, [])

  // FR-06: show who is responsible for the chosen category in the chosen area.
  useEffect(() => {
    if (!form.category) return
    catalogApi.responsibleDepartments(Number(form.category), form.service_area ? Number(form.service_area) : undefined)
      .then(setInfo).catch(() => setInfo(null))
  }, [form.category, form.service_area])

  const category = useMemo(() => categories.find((c) => String(c.id) === form.category), [categories, form.category])

  function update(e: ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) {
    const next = { ...form, [e.target.name]: e.target.value }
    if (e.target.name === 'category') next.subcategory = ''
    setForm(next)
  }

  function pickPhotos(e: ChangeEvent<HTMLInputElement>) {
    const chosen = Array.from(e.target.files ?? [])
    const problems: string[] = []
    if (chosen.length > MAX_PHOTOS) problems.push(`Choose at most ${MAX_PHOTOS} photos.`)
    chosen.forEach((f) => {
      if (!TYPES.includes(f.type)) problems.push(`${f.name}: only JPEG, PNG or WebP images.`)
      if (f.size > MAX_BYTES) problems.push(`${f.name} is larger than 5 MB.`)
    })
    setErrors({ ...errors, photos: problems })
    setPhotos(problems.length ? [] : chosen)
    if (problems.length) e.target.value = ''
  }

  async function submit(e: FormEvent) {
    e.preventDefault()
    setErrors({}); setMessage('')
    if (!point) { setErrors({ location: ['Click the map to mark where the problem is.'] }); return }
    if (!insideServiceArea(point)) { setErrors({ location: ['The pin must be inside the blue service-region box.'] }); return }
    const data = new FormData()
    Object.entries(form).forEach(([k, v]) => { if (v) data.append(k, v) })
    data.append('latitude', point.lat.toFixed(6))
    data.append('longitude', point.lng.toFixed(6))
    photos.forEach((p) => data.append('photos', p))
    setBusy(true)
    try {
      const result = await reportsApi.submit(data)
      navigate(`/citizen/reports/${result.report.id}`, { state: { message: result.detail } })
    } catch (err) {
      if (err instanceof ApiError) { setErrors(err.fieldErrors); setMessage(err.message) }
      else setMessage('Could not reach the server.')
    } finally {
      setBusy(false)
    }
  }

  function useMyLocation() {
    navigator.geolocation?.getCurrentPosition(
      (pos) => setPoint({ lat: pos.coords.latitude, lng: pos.coords.longitude }),
      () => setErrors({ ...errors, location: ['Your location could not be read. Click the map instead.'] }))
  }

  return (
    <Layout title="Report a problem">
      <div className="mb-5"><Alert kind="info">
        CivSync is for civic problems. For a life-threatening emergency call <strong>Rescue 1122</strong> or <strong>Police 15</strong> now.
      </Alert></div>
      <form onSubmit={submit} className="grid gap-5 lg:grid-cols-2" noValidate>
        <div className="space-y-4">
          {message && <Alert kind="error">{message}</Alert>}
          <Select label="Problem category" name="category" value={form.category} onChange={update} errors={errors.category}>
            <option value="">Choose a category…</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </Select>
          {category?.description && <p className="-mt-2 text-xs text-slate-500">{category.description}</p>}
          {!!category?.subcategories?.length && (
            <Select label="Type of problem (optional)" name="subcategory" value={form.subcategory} onChange={update} errors={errors.subcategory}>
              <option value="">Not sure / other</option>
              {category.subcategories.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </Select>
          )}
          <Select label="Service area" name="service_area" value={form.service_area} onChange={update} errors={errors.service_area}>
            <option value="">Choose the area…</option>
            {areas.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
          </Select>
          {form.category && info && <ResponsibleBox info={info} areaChosen={!!form.service_area} />}
          <TextArea label="Describe the problem" name="description" maxLength={2000} value={form.description} onChange={update}
                    errors={errors.description} placeholder="What is the problem, since when, and how bad is it?" />
          <p className="-mt-3 text-right text-xs text-slate-500">{form.description.trim().length} / 2000 (at least 15)</p>
          <div>
            <label htmlFor="field-photos" className="block text-sm font-medium text-slate-700">Photos (optional, up to 3)</label>
            <input id="field-photos" name="photos" type="file" accept="image/jpeg,image/png,image/webp" multiple onChange={pickPhotos}
                   className="mt-1 block w-full text-sm" />
            <p className="mt-1 text-xs text-slate-500">JPEG, PNG or WebP, at most 5 MB each. Location data inside photos is removed.</p>
            {errors.photos?.map((e) => <p key={e} className="mt-1 text-sm text-red-600">{e}</p>)}
          </div>
        </div>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium text-slate-700">Location — click the map to place the pin</p>
            <button type="button" onClick={useMyLocation} className="text-sm text-blue-700 hover:underline">Use my location</button>
          </div>
          <MapPicker value={point} onChange={setPoint} />
          {point && <p className="text-xs text-slate-500">Pin: {point.lat.toFixed(5)}, {point.lng.toFixed(5)}</p>}
          {errors.location?.map((e) => <p key={e} className="text-sm text-red-600">{e}</p>)}
          <Field label="Landmark (optional)" name="location_note" placeholder="e.g. near Committee Chowk" maxLength={200}
                 value={form.location_note} onChange={update} errors={errors.location_note} />
          <Button type="submit" busy={busy}>Submit report</Button>
        </div>
      </form>
    </Layout>
  )
}

function ResponsibleBox({ info, areaChosen }: { info: ResponsibleDepartments; areaChosen: boolean }) {
  if (!areaChosen) return <p className="text-xs text-slate-500">Choose the area to see which department is responsible.</p>
  if (!info.configured) return <Alert kind="info">No responsible department is configured yet for this category in this area.</Alert>
  const line = (r: ResponsibleDepartments['primary'][number]) => (
    <li key={r.department.id}>
      <span className="font-medium">{r.department.name}</span>
      {r.department.helpline && <> · helpline {r.department.helpline}</>}
      {r.notes && <span className="text-slate-500"> — {r.notes}</span>}
    </li>
  )
  return (
    <div className="rounded-md border border-slate-200 bg-white p-3 text-sm" data-testid="responsible">
      <p className="font-medium text-slate-800">Responsible department</p>
      <ul className="mt-1 space-y-0.5">{info.primary.map(line)}</ul>
      {info.supporting.length > 0 && (<><p className="mt-2 font-medium text-slate-800">Also involved</p><ul>{info.supporting.map(line)}</ul></>)}
    </div>
  )
}
