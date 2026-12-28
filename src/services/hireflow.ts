import { apiRequest } from './http'

export interface Department {
  id: number
  name: string
  description: string | null
  is_active: boolean
}

export interface Job {
  id: number
  department_id: number | null
  title: string
  description: string
  location: string | null
  employment_type: string
  experience_level: string | null
  status: 'draft' | 'published' | 'paused' | 'closed'
  salary_min: number | null
  salary_max: number | null
  created_at: string
}

export interface Candidate {
  id: number
  full_name: string
  email: string
  phone: string | null
  location: string | null
  headline: string | null
  resume_url: string | null
  linkedin_url: string | null
  portfolio_url: string | null
  notes: string | null
  created_at: string
}

export interface Application {
  id: number
  candidate_id: number
  job_id: number
  status: string
  source: string | null
  cover_letter: string | null
  applied_at: string
  updated_at: string
}

export interface Interview {
  id: number
  application_id: number
  interviewer_id: number | null
  scheduled_at: string
  duration_minutes: number
  interview_type: string
  location: string | null
  meeting_url: string | null
  status: string
  feedback: string | null
}

export interface Evaluation {
  id: number
  application_id: number
  evaluator_id: number
  technical_score: number
  communication_score: number
  experience_score: number
  culture_score: number
  overall_score: number
  comments: string | null
  created_at: string
}

export interface TeamMember {
  id: number
  department_id: number | null
  full_name: string
  email: string
  role: string
  is_active: boolean
  created_at: string
}

export const api = {
  dashboard: () => apiRequest<Record<string, number>>('/dashboard/stats'),

  jobs: () => apiRequest<Job[]>('/jobs/'),

  createJob: (data: Partial<Job>) =>
    apiRequest<Job>('/jobs/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateJob: (id: number, data: Partial<Job>) =>
    apiRequest<Job>(`/jobs/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    }),

  deleteJob: (id: number) => apiRequest<void>(`/jobs/${id}`, { method: 'DELETE' }),

  candidates: (search = '') =>
    apiRequest<Candidate[]>(`/candidates/${search ? `?search=${encodeURIComponent(search)}` : ''}`),

  createCandidate: (data: Partial<Candidate>) =>
    apiRequest<Candidate>('/candidates/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  applications: () => apiRequest<Application[]>('/applications/'),

  createApplication: (data: { candidate_id: number; job_id: number; source?: string; cover_letter?: string }) =>
    apiRequest<Application>('/applications/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateApplicationStatus: (id: number, status: string, note?: string) =>
    apiRequest<Application>(`/applications/${id}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status, note }),
    }),

  interviews: () => apiRequest<Interview[]>('/interviews/'),

  createInterview: (data: {
    application_id: number
    scheduled_at: string
    duration_minutes: number
    interview_type: string
    location?: string
    meeting_url?: string
  }) =>
    apiRequest<Interview>('/interviews/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateInterview: (id: number, data: Partial<Interview>) =>
    apiRequest<Interview>(`/interviews/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    }),

  deleteInterview: (id: number) => apiRequest<void>(`/interviews/${id}`, { method: 'DELETE' }),

  evaluations: () => apiRequest<Evaluation[]>('/evaluations/'),

  createEvaluation: (data: {
    application_id: number
    technical_score: number
    communication_score: number
    experience_score: number
    culture_score: number
    comments?: string
  }) =>
    apiRequest<Evaluation>('/evaluations/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  departments: () => apiRequest<Department[]>('/departments/'),

  createDepartment: (data: { name: string; description?: string }) =>
    apiRequest<Department>('/departments/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateDepartment: (id: number, data: Partial<Department>) =>
    apiRequest<Department>(`/departments/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    }),

  deleteDepartment: (id: number) => apiRequest<void>(`/departments/${id}`, { method: 'DELETE' }),

  team: () => apiRequest<TeamMember[]>('/team/'),

  createTeamMember: (data: {
    full_name: string
    email: string
    password: string
    role: string
    department_id?: number
  }) =>
    apiRequest<TeamMember>('/team/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateTeamMember: (id: number, data: Partial<TeamMember>) =>
    apiRequest<TeamMember>(`/team/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    }),

  reportsApplications: () => apiRequest<Record<string, any>>('/reports/applications'),

  reportsJobs: () => apiRequest<Record<string, any>>('/reports/jobs'),
}
