// Small reusable form pieces, so every screen looks and behaves the same.
import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode, SelectHTMLAttributes, TextareaHTMLAttributes } from 'react'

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

type SelectProps = SelectHTMLAttributes<HTMLSelectElement> & { label: string; name: string; errors?: string[]; children: ReactNode }

export function Select({ label, name, errors, children, ...select }: SelectProps) {
  return (
    <div>
      <label htmlFor={`field-${name}`} className="block text-sm font-medium text-slate-700">{label}</label>
      <select id={`field-${name}`} name={name}
              className={`mt-1 block w-full rounded-md border bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 ${
                errors?.length ? 'border-red-500' : 'border-slate-300'}`}
              aria-invalid={errors?.length ? true : undefined} {...select}>
        {children}
      </select>
      {errors?.map((e) => <p key={e} className="mt-1 text-sm text-red-600">{e}</p>)}
    </div>
  )
}

type TextAreaProps = TextareaHTMLAttributes<HTMLTextAreaElement> & { label: string; name: string; errors?: string[] }

export function TextArea({ label, name, errors, ...area }: TextAreaProps) {
  return (
    <div>
      <label htmlFor={`field-${name}`} className="block text-sm font-medium text-slate-700">{label}</label>
      <textarea id={`field-${name}`} name={name} rows={4}
                className={`mt-1 block w-full rounded-md border px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 ${
                  errors?.length ? 'border-red-500' : 'border-slate-300'}`}
                aria-invalid={errors?.length ? true : undefined} {...area} />
      {errors?.map((e) => <p key={e} className="mt-1 text-sm text-red-600">{e}</p>)}
    </div>
  )
}

export function StatusBadge({ status, label }: { status: string; label: string }) {
  const colour = status === 'SUBMITTED' ? 'bg-amber-100 text-amber-900' : 'bg-slate-100 text-slate-800'
  return <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${colour}`}>{label}</span>
}

export function SmallButton({ children, tone = 'plain', ...props }: { children: ReactNode; tone?: 'plain' | 'primary' | 'danger' } & ButtonHTMLAttributes<HTMLButtonElement>) {
  const style = { plain: 'border border-slate-300 hover:bg-slate-100', primary: 'bg-blue-700 text-white hover:bg-blue-800',
    danger: 'border border-red-300 text-red-700 hover:bg-red-50' }[tone]
  return <button className={`rounded-md px-3 py-1.5 text-sm font-medium disabled:opacity-60 ${style}`} {...props}>{children}</button>
}
