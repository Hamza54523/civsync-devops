import { useAuth } from '../../auth/AuthContext'
import Card from '../../components/Card'
import Layout from '../../components/Layout'

export default function CitizenHome() {
  const { user } = useAuth()
  return (
    <Layout title={`Welcome, ${user?.full_name ?? ''}`}>
      <div className="grid gap-4 sm:grid-cols-2">
        <Card title="Report a problem" text="Choose the problem type, mark it on the map and add photos." to="/citizen/reports/new" />
        <Card title="My reports" text="See your reports, their reference numbers and status." to="/citizen/reports" />
      </div>
    </Layout>
  )
}
