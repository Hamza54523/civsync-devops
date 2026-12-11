// Shapes of the data the Django API sends back (they match the *Out serializers in backend/*/api/serializers.py).

// ---- accounts (WBS 5.1) ----
export type Role = 'CITIZEN' | 'OFFICER' | 'ADMIN'

export type User = {
  id: number
  email: string
  full_name: string
  phone: string
  role: Role
  role_display: string
  department: number | null
  department_name: string | null
  email_verified: boolean
  must_change_password: boolean
}

export type Officer = {
  id: number
  email: string
  full_name: string
  phone: string
  department: number
  department_name: string
  is_active: boolean
  must_change_password: boolean
  date_joined: string
}

// ---- configuration (WBS 5.2) ----
export type Department = {
  id: number
  name: string
  short_name: string
  helpline: string
  website: string
  description: string
  is_active: boolean
}

export type Subcategory = { id: number; name: string; description: string }

export type Category = { id: number; name: string; description: string; is_active: boolean; subcategories?: Subcategory[] }

export type AdminSubcategory = Subcategory & { category: number; category_name: string; is_active: boolean }

export type ServiceArea = { id: number; name: string; description: string; is_active: boolean }

export type Responsibility = 'PRIMARY' | 'SUPPORTING'

export type Rule = {
  id: number
  category: number
  category_name: string
  service_area: number
  service_area_name: string
  department: number
  department_name: string
  responsibility: Responsibility
  responsibility_display: string
  notes: string
  is_active: boolean
}

export type ResponsibleDepartment = { service_area: string; department: Department; responsibility: Responsibility; notes: string }

export type ResponsibleDepartments = {
  category: Category
  configured: boolean
  primary: ResponsibleDepartment[]
  supporting: ResponsibleDepartment[]
}

export type ConfigKind = 'departments' | 'categories' | 'subcategories' | 'service-areas' | 'rules'

// ---- citizen reports (WBS 5.3) ----
export type ReportSummary = {
  id: number
  reference: string
  category_name: string
  subcategory_name: string | null
  service_area_name: string
  status: string
  status_display: string
  created_at: string
  updated_at: string
}

export type ReportDetail = ReportSummary & {
  description: string
  latitude: string
  longitude: string
  location_note: string
  history: { status: string; status_display: string; note: string; created_at: string }[]
  photos: { id: number; url: string }[]
}
