// Calls to the citizen reporting module (WBS 5.3). See backend/reports/api/urls.py.
import type { ReportDetail, ReportSummary } from '../types'
import { api, post } from './http'

export const reportsApi = {
  submit: (form: FormData) => post<{ detail: string; report: ReportDetail }>('/api/reports/', form),
  mine: () => api<ReportSummary[]>('/api/reports/mine/'),
  get: (id: number | string) => api<ReportDetail>(`/api/reports/${id}/`),
}
