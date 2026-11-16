// Small reusable form pieces, so every screen looks and behaves the same.
import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode } from 'react'

type FieldProps = InputHTMLAttributes<HTMLInputElement> & { label: string; name: string; errors?: string[] }

export function Field({ label, name, errors, ...input }: FieldProps) {
  const id = `field-${name}`
  return (
    <div>
      <label htmlFor={id} className="block text-sm font-medium text-slate-700">{label}</label>
      <input
        id={id}
        name={name}
        className={`mt-1 block w-full rounded-md border px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 ${
          errors?.length ? 'border-red-500' : 'border-slate-300'
        }`}
        aria-invalid={errors?.length ? true : undefined}
        {...input}
      />
      {errors?.map((e) => <p key={e} className="mt-1 text-sm text-red-600">{e}</p>)}
    </div>
  )
}

export function Alert({ kind, children }: { kind: 'error' | 'success' | 'info'; children: ReactNode }) {
  const style = { error: 'bg-red-50 text-red-800 border-red-200', success: 'bg-green-50 text-green-800 border-green-200',
    info: 'bg-blue-50 text-blue-800 border-blue-200' }[kind]
  return <div role={kind === 'error' ? 'alert' : 'status'} className={`rounded-md border px-3 py-2 text-sm ${style}`}>{children}</div>
}

export function Button({ children, busy, ...props }: { children: ReactNode; busy?: boolean } & ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      className="w-full rounded-md bg-blue-700 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800 disabled:opacity-60"
      disabled={busy || props.disabled}
      {...props}
    >
      {busy ? 'Please wait…' : children}
    </button>
  )
}

export function AuthCard({ title, subtitle, children }: { title: string; subtitle?: string; children: ReactNode }) {
  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 px-4 py-10">
      <div className="w-full max-w-md">
        <p className="mb-6 text-center text-2xl font-bold text-blue-900">CivSync</p>
        <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
          <h1 className="text-xl font-semibold text-slate-900">{title}</h1>
          {subtitle && <p className="mt-1 text-sm text-slate-600">{subtitle}</p>}
          <div className="mt-5">{children}</div>
        </div>
        <EmergencyNotice />
      </div>
    </main>
  )
}

export function EmergencyNotice() {
  return (
    <p className="mt-4 text-center text-xs text-slate-500">
      For a life-threatening emergency call Rescue 1122 or Police 15. CivSync does not dispatch emergency services.
    </p>
  )
}
