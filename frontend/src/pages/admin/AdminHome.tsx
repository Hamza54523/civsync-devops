import Card from '../../components/Card'
import Layout from '../../components/Layout'

export default function AdminHome() {
  return (
    <Layout title="Administrator">
      <div className="grid gap-4 sm:grid-cols-2">
        <Card title="Officer accounts" text="Create, edit and deactivate department officers." to="/admin/officers" />
        <Card title="Configuration" text="Departments, categories, service areas and which department is responsible." to="/admin/configuration" />
      </div>
    </Layout>
  )
}
