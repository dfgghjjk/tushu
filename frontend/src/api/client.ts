import axios from 'axios'

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api/v1'
const TOKEN_KEY = 'office-attendance-token'

export interface UserInfo {
  id: number
  username: string
  role: string
  last_login_at: string | null
}

export interface Department {
  id: number
  name: string
  parent_id: number | null
  leader: string | null
  status: boolean
  created_at: string
}

export interface Employee {
  id: number
  employee_no: string
  name: string
  gender: string | null
  phone: string | null
  department_id: number | null
  department_name: string | null
  position: string | null
  hire_date: string | null
  status: boolean
  created_at: string
  has_face_profile: boolean
}

export interface FaceProfile {
  id: number
  employee_id: number
  feature_version: string
  sample_count: number
  quality_score: number
  encrypted_flag: boolean
  updated_at: string
}

export interface AttendanceDecision {
  matched: boolean
  employee_id: number | null
  employee_name: string | null
  employee_no: string | null
  similarity_score: number
  quality_score: number
  result_type: string | null
  check_type: string | null
  message: string
}

export interface AttendanceRecord {
  id: number
  employee_id: number
  employee_name: string | null
  employee_no: string | null
  record_date: string
  check_time: string
  check_type: string
  result_type: string
  similarity_score: number
  device_id: number | null
  remark: string | null
}

export interface TodayOverview {
  date: string
  total_records: number
  on_time: number
  late: number
  early_leave: number
  duplicate: number
}

export interface MonthlySummaryRow {
  employee_id: number
  employee_no: string
  name: string
  total: number
  late_count: number
  early_count: number
  on_time_count: number
}

export interface SettingItem {
  config_key: string
  config_value: string
  description: string | null
}

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const tokenStorage = {
  get() {
    return localStorage.getItem(TOKEN_KEY)
  },
  set(token: string) {
    localStorage.setItem(TOKEN_KEY, token)
  },
  clear() {
    localStorage.removeItem(TOKEN_KEY)
  },
}

export default client
