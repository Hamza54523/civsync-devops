// Shapes of the data the Django API sends back.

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
  must_change_password: boolean
}

export type Department = {
  id: number
  name: string
  short_name: string
  helpline: string
  website: string
  is_active: boolean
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
