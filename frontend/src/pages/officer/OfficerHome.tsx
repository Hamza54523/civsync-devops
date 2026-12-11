import { useAuth } from '../../auth/AuthContext'
import Card from '../../components/Card'
import Layout from '../../components/Layout'

export default function OfficerHome() {
  const { user } = useAuth()
  return (
    <Layout title="Department tasks">
      <p className="text-slate-700">Department: <span className="font-medium">{user?.department_name}</span></p>
      <div className="mt-4"><Card title="Assigned tasks" text="Tasks routed to your department will appear here (WBS 5.5, Increment 3)." /></div>
    </Layout>
  )
}
