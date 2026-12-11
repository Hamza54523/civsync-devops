// Calls to the configuration module (WBS 5.2). See backend/catalog/api/urls.py.
import type { Category, ConfigKind, Department, ResponsibleDepartments, ServiceArea } from '../types'
import { api, del, patch, post } from './http'

export const catalogApi = {
  categories: () => api<Category[]>('/api/catalog/categories/'),
  serviceAreas: () => api<ServiceArea[]>('/api/catalog/service-areas/'),
  activeDepartments: () => api<Department[]>('/api/catalog/departments/'),
  responsibleDepartments: (categoryId: number, areaId?: number) =>
    api<ResponsibleDepartments>(`/api/catalog/categories/${categoryId}/departments/${areaId ? `?area=${areaId}` : ''}`),
}

// Admin configuration: the same five calls for every kind of item.
export const configApi = {
  list: <T>(kind: ConfigKind) => api<T[]>(`/api/admin/${kind}/`),
  create: <T>(kind: ConfigKind, body: Record<string, unknown>) => post<T>(`/api/admin/${kind}/`, body),
  update: <T>(kind: ConfigKind, id: number, body: Record<string, unknown>) => patch<T>(`/api/admin/${kind}/${id}/`, body),
  remove: (kind: ConfigKind, id: number) => del(`/api/admin/${kind}/${id}/`),
}
