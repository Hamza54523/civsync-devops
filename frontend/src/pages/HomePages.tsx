// Placeholder home pages for each role. Their real content is built in later increments.
import { Link } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import Layout from '../components/Layout'

function Card({ title, text, to }: { title: string; text: string; to?: string }) {
  const body = (
    <div className="rounded-lg border border-slate-200 bg-white p-5">
      <p className="font-semibold text-slate-900">{title}</p>
      <p className="mt-1 text-sm text-slate-600">{text}</p>
    </div>
  )
  return to ? <Link to={to} className="block hover:shadow-sm">{body}</Link> : body
}

export function CitizenHome() {
  const { user } = useAuth()
  return (
    <Layout title={`Welcome, ${user?.full_name ?? ''}`}>
      <div className="grid gap-4 sm:grid-cols-2">
        <Card title="My reports" text="Your submitted reports will appear here (Increment 2)." />
        <Card title="Report a problem" text="Report form with map location — coming in Increment 2." />
      </div>
    </Layout>
  )
}

export function OfficerHome() {
  const { user } = useAuth()
  return (
    <Layout title="Department tasks">
      <p className="text-slate-700">Department: <span className="font-medium">{user?.department_name}</span></p>
      <div className="mt-4"><Card title="Assigned tasks" text="Tasks routed to your department will appear here (Increment 3)." /></div>
    </Layout>
  )
}

export function AdminHome() {
  return (
    <Layout title="Administrator dashboard">
      <div className="grid gap-4 sm:grid-cols-2">
        <Card title="Officer accounts" text="Create, edit and deactivate department officers." to="/admin/officers" />
        <Card title="Departments, categories and rules" text="Configuration screens — coming in Increment 1 (WBS 5.2)." />
      </div>
    </Layout>
  )
}
