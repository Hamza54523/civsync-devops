import { useEffect, useState } from 'react'
import { getHealth, type HealthResponse } from './api'

// Base page: proves React -> Django -> PostgreSQL are connected.
// Real screens (login, report form, dashboards) are built module by module.
export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getHealth().then(setHealth).catch((err: Error) => setError(err.message))
  }, [])

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900">
      <div className="mx-auto max-w-xl px-4 py-16">
        <h1 className="text-3xl font-semibold">CivSync</h1>
        <p className="mt-1 text-slate-600">Smart Civic Complaint &amp; Incident Coordination System</p>

        <section className="mt-8 rounded-lg border border-slate-200 bg-white p-5">
          <h2 className="font-medium">System check</h2>
          {!health && !error && <p className="mt-2 text-slate-500">Checking backend…</p>}
          {health && (
            <p className="mt-2 text-green-700">
              Backend is running ({health.service}), database: {health.database}
            </p>
          )}
          {error && (
            <p className="mt-2 text-red-700">
              Cannot reach the backend: {error}. Is Django running on port 8000?
            </p>
          )}
        </section>

        <p className="mt-6 text-sm text-slate-500">
          For a life-threatening emergency call Rescue 1122 or Police 15. CivSync does not dispatch emergency services.
        </p>
      </div>
    </main>
  )
}
