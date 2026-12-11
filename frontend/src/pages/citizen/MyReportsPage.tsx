// FR-11 view previous reports, FR-10 current status.
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Layout from '../../components/Layout'
import { Alert, StatusBadge } from '../../components/ui'
import { reportsApi } from '../../services/reportsApi'
import type { ReportSummary } from '../../types'
import { formatDate } from '../../utils/format'


export default function MyReportsPage() {
  const [reports, setReports] = useState<ReportSummary[] | null>(null)
  const [error, setError] = useState('')

  useEffect(() => { reportsApi.mine().then(setReports).catch(() => setError('Could not load your reports.')) }, [])

  return (
    <Layout title="My reports">
      {error && <Alert kind="error">{error}</Alert>}
      {reports?.length === 0 && (
        <p className="text-slate-600">You have not reported anything yet. <Link to="/citizen/reports/new" className="text-blue-700 hover:underline">Report a problem</Link></p>
      )}
      {!!reports?.length && (
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr><th className="px-4 py-2">Reference</th><th className="px-4 py-2">Problem</th><th className="px-4 py-2">Area</th>
                <th className="px-4 py-2">Status</th><th className="px-4 py-2">Submitted</th></tr>
            </thead>
            <tbody>
              {reports.map((r) => (
                <tr key={r.id} className="border-t border-slate-100">
                  <td className="px-4 py-2"><Link to={`/citizen/reports/${r.id}`} className="font-medium text-blue-700 hover:underline">{r.reference}</Link></td>
                  <td className="px-4 py-2">{r.category_name}{r.subcategory_name && <span className="text-slate-500"> / {r.subcategory_name}</span>}</td>
                  <td className="px-4 py-2">{r.service_area_name}</td>
                  <td className="px-4 py-2"><StatusBadge status={r.status} label={r.status_display} /></td>
                  <td className="px-4 py-2 text-slate-600">{formatDate(r.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Layout>
  )
}
