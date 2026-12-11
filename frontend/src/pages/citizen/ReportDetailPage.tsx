// One report: reference, details, location, photos and status history (FR-09, FR-10).
import { useEffect, useState } from 'react'
import { Link, useLocation, useParams } from 'react-router-dom'
import Layout from '../../components/Layout'
import { MapPicker } from '../../components/MapPicker'
import { Alert, StatusBadge } from '../../components/ui'
import { reportsApi } from '../../services/reportsApi'
import type { ReportDetail } from '../../types'
import { formatDate } from '../../utils/format'

export default function ReportDetailPage() {
  const { id } = useParams()
  const notice = (useLocation().state as { message?: string } | null)?.message
  const [report, setReport] = useState<ReportDetail | null>(null)
  const [error, setError] = useState('')

  useEffect(() => { reportsApi.get(id!).then(setReport).catch(() => setError('Report not found.')) }, [id])

  return (
    <Layout title={report ? `Report ${report.reference}` : 'Report'}>
      {notice && <div className="mb-4"><Alert kind="success">{notice}</Alert></div>}
      {error && <Alert kind="error">{error}</Alert>}
      {report && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="space-y-4">
            <dl className="grid grid-cols-3 gap-y-2 rounded-lg border border-slate-200 bg-white p-4 text-sm">
              <dt className="text-slate-500">Status</dt><dd className="col-span-2"><StatusBadge status={report.status} label={report.status_display} /></dd>
              <dt className="text-slate-500">Problem</dt><dd className="col-span-2">{report.category_name}{report.subcategory_name && ` / ${report.subcategory_name}`}</dd>
              <dt className="text-slate-500">Area</dt><dd className="col-span-2">{report.service_area_name}</dd>
              <dt className="text-slate-500">Submitted</dt><dd className="col-span-2">{formatDate(report.created_at)}</dd>
              {report.location_note && (<><dt className="text-slate-500">Landmark</dt><dd className="col-span-2">{report.location_note}</dd></>)}
            </dl>
            <div className="rounded-lg border border-slate-200 bg-white p-4 text-sm">
              <p className="font-medium text-slate-800">Description</p>
              <p className="mt-1 whitespace-pre-wrap text-slate-700">{report.description}</p>
            </div>
            {report.photos.length > 0 && (
              <div className="flex flex-wrap gap-3">
                {report.photos.map((p) => <img key={p.id} src={p.url} alt="Evidence" className="h-28 w-36 rounded-md border object-cover" />)}
              </div>
            )}
            <div className="rounded-lg border border-slate-200 bg-white p-4 text-sm">
              <p className="font-medium text-slate-800">Progress</p>
              <ol className="mt-2 space-y-2">
                {report.history.map((h, i) => (
                  <li key={i} className="border-l-2 border-blue-200 pl-3">
                    <span className="font-medium">{h.status_display}</span> · <span className="text-slate-500">{formatDate(h.created_at)}</span>
                    {h.note && <p className="text-slate-600">{h.note}</p>}
                  </li>
                ))}
              </ol>
            </div>
          </div>
          <MapPicker value={{ lat: Number(report.latitude), lng: Number(report.longitude) }} readOnly height={360} />
        </div>
      )}
      <p className="mt-6"><Link to="/citizen/reports" className="text-sm text-blue-700 hover:underline">← All my reports</Link></p>
    </Layout>
  )
}
