import { Link } from 'react-router-dom'

export default function Card({ title, text, to }: { title: string; text: string; to?: string }) {
  const body = (
    <div className="h-full rounded-lg border border-slate-200 bg-white p-5">
      <p className="font-semibold text-slate-900">{title}</p>
      <p className="mt-1 text-sm text-slate-600">{text}</p>
    </div>
  )
  return to ? <Link to={to} className="block h-full hover:shadow-sm">{body}</Link> : body
}
