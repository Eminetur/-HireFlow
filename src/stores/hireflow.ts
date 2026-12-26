import { defineStore } from 'pinia'

export type JobStatus = 'Yayında' | 'Taslak' | 'Kapalı' | 'Aktif' | 'Pasif'
export type ApplicationStage = 'Yeni' | 'İncelemede' | 'Mülakat' | 'Teklif' | 'İşe Alındı'
export type InterviewStatus = 'Planlandı' | 'Tamamlandı' | 'İptal'
export type Stage = ApplicationStage

export interface HireFlowJob {
  id: number
  title: string
  department: string
  location: string
  type: string
  status: JobStatus
  applicants: number
  applications: number
  date?: string
  createdAt: string
}

export interface HireFlowCandidate {
  id: number
  name: string
  email: string
  phone: string
  position: string
  role?: string
  experience: string
  location: string
  initials: string
  color?: string
  date?: string
  status: string
  score: number
  createdAt: string
}

export interface HireFlowApplication {
  id: number
  candidateId: number
  jobId: number
  name: string
  initials: string
  position: string
  email: string
  date: string
  score: number
  color: string
  stage: ApplicationStage
}

export interface HireFlowInterview {
  id: number
  candidateId: number
  candidate: string
  initials: string
  position: string
  date: string
  time: string
  duration: number | string
  type: string
  interviewer: string
  status: InterviewStatus
}

export interface HireFlowEvaluation {
  id: number
  candidateId: number
  name: string
  initials: string
  position: string
  interviewer: string
  date: string
  technical: number
  communication: number
  problemSolving: number
  culture: number
  recommendation: string
  strengths: string
  improvements: string
  notes: string
}

export interface HireFlowDepartment {
  id: number
  name: string
  description: string
  manager: string
  initials: string
  employees: number
  color: string
  active: boolean
}

export interface HireFlowTeamMember {
  id: number
  name: string
  email: string
  role: string
  department: string
  initials: string
  active: boolean
  lastActive: string
}

export type Candidate = HireFlowCandidate
export type Application = HireFlowApplication
export type Interview = HireFlowInterview
export type Department = HireFlowDepartment
export type TeamMember = HireFlowTeamMember

const today = () => {
  const date = new Date()
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

const initialsOf = (name: string) =>
  name
    .trim()
    .split(/\s+/)
    .map((part) => part[0] ?? '')
    .slice(0, 2)
    .join('')
    .toLocaleUpperCase('tr-TR')

export const useHireFlowStore = defineStore('hireflow', {
  state: () => ({
    jobs: [
      {
        id: 1,
        title: 'Senior Frontend Developer',
        department: 'Yazılım Geliştirme',
        location: 'İstanbul',
        type: 'Tam Zamanlı',
        status: 'Yayında' as JobStatus,
        applicants: 2,
        applications: 2,
        date: '2026-12-15',
        createdAt: '2026-12-15',
      },
      {
        id: 2,
        title: 'Backend Developer',
        department: 'Yazılım Geliştirme',
        location: 'Uzaktan',
        type: 'Tam Zamanlı',
        status: 'Yayında' as JobStatus,
        applicants: 2,
        applications: 2,
        date: '2026-12-14',
        createdAt: '2026-12-14',
      },
      {
        id: 3,
        title: 'UI/UX Designer',
        department: 'Ürün ve Tasarım',
        location: 'İstanbul',
        type: 'Hibrit',
        status: 'Yayında' as JobStatus,
        applicants: 1,
        applications: 1,
        date: '2026-12-12',
        createdAt: '2026-12-12',
      },
      {
        id: 4,
        title: 'Product Manager',
        department: 'Ürün ve Tasarım',
        location: 'İstanbul',
        type: 'Tam Zamanlı',
        status: 'Yayında' as JobStatus,
        applicants: 1,
        applications: 1,
        date: '2026-12-10',
        createdAt: '2026-12-10',
      },
      {
        id: 5,
        title: 'Data Analyst',
        department: 'Veri',
        location: 'Uzaktan',
        type: 'Tam Zamanlı',
        status: 'Taslak' as JobStatus,
        applicants: 1,
        applications: 1,
        date: '2026-12-08',
        createdAt: '2026-12-08',
      },
      {
        id: 6,
        title: 'DevOps Engineer',
        department: 'Yazılım Geliştirme',
        location: 'İstanbul',
        type: 'Hibrit',
        status: 'Yayında' as JobStatus,
        applicants: 1,
        applications: 1,
        date: '2026-12-05',
        createdAt: '2026-12-05',
      },
    ] as HireFlowJob[],

    candidates: [
      {
        id: 1,
        name: 'Ayşe Yılmaz',
        email: 'ayse@example.com',
        phone: '+90 555 100 10 01',
        position: 'Frontend Developer',
        experience: '4 yıl',
        location: 'İstanbul',
        initials: 'AY',
        status: 'Yeni',
        score: 92,
        createdAt: '2026-12-20',
      },
      {
        id: 2,
        name: 'Mehmet Demir',
        email: 'mehmet@example.com',
        phone: '+90 555 100 10 02',
        position: 'Backend Developer',
        experience: '5 yıl',
        location: 'Ankara',
        initials: 'MD',
        status: 'İncelemede',
        score: 88,
        createdAt: '2026-12-19',
      },
      {
        id: 3,
        name: 'Zeynep Kaya',
        email: 'zeynep@example.com',
        phone: '+90 555 100 10 03',
        position: 'UI/UX Designer',
        experience: '3 yıl',
        location: 'İzmir',
        initials: 'ZK',
        status: 'Mülakat',
        score: 85,
        createdAt: '2026-12-18',
      },
      {
        id: 4,
        name: 'Can Arslan',
        email: 'can@example.com',
        phone: '+90 555 100 10 04',
        position: 'Product Manager',
        experience: '6 yıl',
        location: 'İstanbul',
        initials: 'CA',
        status: 'Teklif',
        score: 90,
        createdAt: '2026-12-17',
      },
      {
        id: 5,
        name: 'Elif Şahin',
        email: 'elif@example.com',
        phone: '+90 555 100 10 05',
        position: 'Data Analyst',
        experience: '2 yıl',
        location: 'Bursa',
        initials: 'EŞ',
        status: 'Yeni',
        score: 79,
        createdAt: '2026-12-16',
      },
      {
        id: 6,
        name: 'Burak Çelik',
        email: 'burak@example.com',
        phone: '+90 555 100 10 06',
        position: 'DevOps Engineer',
        experience: '4 yıl',
        location: 'Ankara',
        initials: 'BÇ',
        status: 'İncelemede',
        score: 86,
        createdAt: '2026-12-15',
      },
      {
        id: 7,
        name: 'Deniz Aydın',
        email: 'deniz@example.com',
        phone: '+90 555 100 10 07',
        position: 'Frontend Developer',
        experience: '3 yıl',
        location: 'İstanbul',
        initials: 'DA',
        status: 'Mülakat',
        score: 83,
        createdAt: '2026-12-14',
      },
      {
        id: 8,
        name: 'Ece Koç',
        email: 'ece@example.com',
        phone: '+90 555 100 10 08',
        position: 'Backend Developer',
        experience: '5 yıl',
        location: 'İzmir',
        initials: 'EK',
        status: 'İşe Alındı',
        score: 91,
        createdAt: '2026-12-13',
      },
    ] as HireFlowCandidate[],

    applications: [
      {
        id: 1,
        candidateId: 1,
        jobId: 1,
        name: 'Ayşe Yılmaz',
        initials: 'AY',
        position: 'Senior Frontend Developer',
        email: 'ayse@example.com',
        date: '2026-12-20',
        score: 92,
        color: '#7c6cf2',
        stage: 'Yeni' as ApplicationStage,
      },
      {
        id: 2,
        candidateId: 2,
        jobId: 2,
        name: 'Mehmet Demir',
        initials: 'MD',
        position: 'Backend Developer',
        email: 'mehmet@example.com',
        date: '2026-12-19',
        score: 88,
        color: '#20a779',
        stage: 'İncelemede' as ApplicationStage,
      },
      {
        id: 3,
        candidateId: 3,
        jobId: 3,
        name: 'Zeynep Kaya',
        initials: 'ZK',
        position: 'UI/UX Designer',
        email: 'zeynep@example.com',
        date: '2026-12-18',
        score: 85,
        color: '#e6a23c',
        stage: 'Mülakat' as ApplicationStage,
      },
      {
        id: 4,
        candidateId: 4,
        jobId: 4,
        name: 'Can Arslan',
        initials: 'CA',
        position: 'Product Manager',
        email: 'can@example.com',
        date: '2026-12-17',
        score: 90,
        color: '#e879a5',
        stage: 'Teklif' as ApplicationStage,
      },
      {
        id: 5,
        candidateId: 5,
        jobId: 5,
        name: 'Elif Şahin',
        initials: 'EŞ',
        position: 'Data Analyst',
        email: 'elif@example.com',
        date: '2026-12-16',
        score: 79,
        color: '#5498df',
        stage: 'Yeni' as ApplicationStage,
      },
      {
        id: 6,
        candidateId: 6,
        jobId: 6,
        name: 'Burak Çelik',
        initials: 'BÇ',
        position: 'DevOps Engineer',
        email: 'burak@example.com',
        date: '2026-12-15',
        score: 86,
        color: '#20a779',
        stage: 'İncelemede' as ApplicationStage,
      },
      {
        id: 7,
        candidateId: 7,
        jobId: 1,
        name: 'Deniz Aydın',
        initials: 'DA',
        position: 'Senior Frontend Developer',
        email: 'deniz@example.com',
        date: '2026-12-14',
        score: 83,
        color: '#7c6cf2',
        stage: 'Mülakat' as ApplicationStage,
      },
      {
        id: 8,
        candidateId: 8,
        jobId: 2,
        name: 'Ece Koç',
        initials: 'EK',
        position: 'Backend Developer',
        email: 'ece@example.com',
        date: '2026-12-13',
        score: 91,
        color: '#5498df',
        stage: 'İşe Alındı' as ApplicationStage,
      },
    ] as HireFlowApplication[],

    interviews: [
      {
        id: 1,
        candidateId: 3,
        candidate: 'Zeynep Kaya',
        initials: 'ZK',
        position: 'UI/UX Designer',
        date: '2026-12-22',
        time: '10:00',
        duration: 45,
        type: 'Teknik Mülakat',
        interviewer: 'Emine Turan',
        status: 'Planlandı' as InterviewStatus,
      },
      {
        id: 2,
        candidateId: 2,
        candidate: 'Mehmet Demir',
        initials: 'MD',
        position: 'Backend Developer',
        date: '2026-12-22',
        time: '13:30',
        duration: 60,
        type: 'Teknik Mülakat',
        interviewer: 'Emine Turan',
        status: 'Planlandı' as InterviewStatus,
      },
      {
        id: 3,
        candidateId: 7,
        candidate: 'Deniz Aydın',
        initials: 'DA',
        position: 'Frontend Developer',
        date: '2026-12-23',
        time: '11:00',
        duration: 45,
        type: 'İK Görüşmesi',
        interviewer: 'İK Ekibi',
        status: 'Planlandı' as InterviewStatus,
      },
      {
        id: 4,
        candidateId: 1,
        candidate: 'Ayşe Yılmaz',
        initials: 'AY',
        position: 'Frontend Developer',
        date: '2026-12-24',
        time: '14:00',
        duration: 60,
        type: 'Teknik Mülakat',
        interviewer: 'Emine Turan',
        status: 'Planlandı' as InterviewStatus,
      },
      {
        id: 5,
        candidateId: 4,
        candidate: 'Can Arslan',
        initials: 'CA',
        position: 'Product Manager',
        date: '2026-12-19',
        time: '10:30',
        duration: 45,
        type: 'İK Görüşmesi',
        interviewer: 'İK Ekibi',
        status: 'Tamamlandı' as InterviewStatus,
      },
      {
        id: 6,
        candidateId: 5,
        candidate: 'Elif Şahin',
        initials: 'EŞ',
        position: 'Data Analyst',
        date: '2026-12-18',
        time: '15:00',
        duration: 45,
        type: 'Online Görüşme',
        interviewer: 'İK Ekibi',
        status: 'Tamamlandı' as InterviewStatus,
      },
    ] as HireFlowInterview[],

    evaluations: [
      {
        id: 1,
        candidateId: 1,
        name: 'Ayşe Yılmaz',
        initials: 'AY',
        position: 'Frontend Developer',
        interviewer: 'Ahmet Yıldız',
        date: '21 Ara 2026',
        technical: 95,
        communication: 90,
        problemSolving: 92,
        culture: 88,
        recommendation: 'Olumlu',
        strengths: 'Vue.js ve TypeScript bilgisi güçlü. Sistem tasarımında başarılı.',
        improvements: 'Test otomasyonu konusunda deneyimini artırabilir.',
        notes: 'Teknik mülakat performansı oldukça başarılı. Ekip uyumu yüksek görünüyor.',
      },
      {
        id: 2,
        candidateId: 2,
        name: 'Mehmet Demir',
        initials: 'MD',
        position: 'Backend Developer',
        interviewer: 'Selin Arslan',
        date: '20 Ara 2026',
        technical: 82,
        communication: 85,
        problemSolving: 78,
        culture: 90,
        recommendation: 'Olumlu',
        strengths: 'Python ve API geliştirme konusunda iyi seviyede.',
        improvements: 'Veritabanı optimizasyonu ve ölçeklenebilirlik konularında gelişebilir.',
        notes: 'Genel olarak pozisyon için uygun bir aday.',
      },
      {
        id: 3,
        candidateId: 3,
        name: 'Zeynep Kaya',
        initials: 'ZK',
        position: 'UI/UX Designer',
        interviewer: 'Ece Koç',
        date: '19 Ara 2026',
        technical: 92,
        communication: 96,
        problemSolving: 89,
        culture: 94,
        recommendation: 'Kesinlikle olumlu',
        strengths: 'Güçlü portfolyo, kullanıcı araştırması ve tasarım sistemi deneyimi.',
        improvements: 'Geliştirilmesi gereken belirgin bir alan gözlenmedi.',
        notes: 'Portfolyo sunumu ve problem çözme yaklaşımı çok başarılı.',
      },
      {
        id: 4,
        candidateId: 4,
        name: 'Can Arslan',
        initials: 'CA',
        position: 'Product Manager',
        interviewer: 'Mert Kaya',
        date: '18 Ara 2026',
        technical: 70,
        communication: 82,
        problemSolving: 75,
        culture: 80,
        recommendation: 'Kararsız',
        strengths: 'Paydaş iletişimi ve ekip koordinasyonu başarılı.',
        improvements: 'Ürün analitiği ve teknik ürün yönetimi konularında daha fazla deneyim gerekli.',
        notes: 'Bir sonraki görüşmede ürün stratejisi üzerine detaylı konuşulmalı.',
      },
    ] as HireFlowEvaluation[],

    departments: [
      {
        id: 1,
        name: 'Yazılım Geliştirme',
        description: 'Web, mobil ve backend ürün geliştirme ekipleri.',
        manager: 'Ahmet Yıldız',
        initials: 'AY',
        employees: 18,
        color: '#7668e8',
        active: true,
      },
      {
        id: 2,
        name: 'Ürün ve Tasarım',
        description: 'Ürün stratejisi, kullanıcı deneyimi ve arayüz tasarımı.',
        manager: 'Ece Koç',
        initials: 'EK',
        employees: 9,
        color: '#e99a48',
        active: true,
      },
      {
        id: 3,
        name: 'İnsan Kaynakları',
        description: 'İşe alım, çalışan deneyimi ve yetenek yönetimi.',
        manager: 'Selin Arslan',
        initials: 'SA',
        employees: 6,
        color: '#36a779',
        active: true,
      },
      {
        id: 4,
        name: 'Pazarlama',
        description: 'Marka yönetimi, dijital pazarlama ve iletişim.',
        manager: 'Mert Kaya',
        initials: 'MK',
        employees: 11,
        color: '#4c91d9',
        active: true,
      },
      {
        id: 5,
        name: 'Finans',
        description: 'Finansal planlama, bütçe ve muhasebe operasyonları.',
        manager: 'Deniz Aydın',
        initials: 'DA',
        employees: 5,
        color: '#d66b8a',
        active: true,
      },
      {
        id: 6,
        name: 'Müşteri Başarısı',
        description: 'Müşteri ilişkileri, destek ve memnuniyet yönetimi.',
        manager: 'Can Arslan',
        initials: 'CA',
        employees: 8,
        color: '#37a6ae',
        active: true,
      },
    ] as HireFlowDepartment[],

    teamMembers: [
      {
        id: 1,
        name: 'Ahmet Yıldız',
        email: 'ahmet@hireflow.dev',
        role: 'Yönetici',
        department: 'Yazılım Geliştirme',
        initials: 'AY',
        active: true,
        lastActive: 'Şimdi aktif',
      },
      {
        id: 2,
        name: 'Selin Arslan',
        email: 'selin@hireflow.dev',
        role: 'İşe Alım Uzmanı',
        department: 'İnsan Kaynakları',
        initials: 'SA',
        active: true,
        lastActive: '10 dakika önce',
      },
      {
        id: 3,
        name: 'Ece Koç',
        email: 'ece@hireflow.dev',
        role: 'İşe Alım Uzmanı',
        department: 'Ürün ve Tasarım',
        initials: 'EK',
        active: true,
        lastActive: '1 saat önce',
      },
      {
        id: 4,
        name: 'Mert Kaya',
        email: 'mert@hireflow.dev',
        role: 'Görüşmeci',
        department: 'Pazarlama',
        initials: 'MK',
        active: true,
        lastActive: 'Bugün',
      },
      {
        id: 5,
        name: 'Deniz Aydın',
        email: 'deniz@hireflow.dev',
        role: 'Görüntüleyici',
        department: 'Finans',
        initials: 'DA',
        active: false,
        lastActive: '3 gün önce',
      },
      {
        id: 6,
        name: 'Can Arslan',
        email: 'can@hireflow.dev',
        role: 'Görüşmeci',
        department: 'Müşteri Başarısı',
        initials: 'CA',
        active: true,
        lastActive: 'Dün',
      },
    ] as HireFlowTeamMember[],
  }),

  getters: {
    activeJobs: (state) => state.jobs.filter((job) => job.status === 'Yayında'),
    activeDepartments: (state) => state.departments.filter((department) => department.active),
    activeTeamMembers: (state) => state.teamMembers.filter((member) => member.active),
  },

  actions: {
    syncJobCounts() {
      this.jobs.forEach((job) => {
        const count = this.applications.filter((application) => application.jobId === job.id).length
        job.applicants = count
        job.applications = count
      })
    },

    addJob(
      job: Pick<HireFlowJob, 'title' | 'department' | 'location' | 'type'> & Partial<Pick<HireFlowJob, 'status'>>,
    ) {
      const date = today()
      this.jobs.unshift({
        ...job,
        status: job.status ?? 'Yayında',
        id: Date.now(),
        applicants: 0,
        applications: 0,
        date,
        createdAt: date,
      })
    },

    updateJobStatus(id: number, status: JobStatus) {
      const job = this.jobs.find((item) => item.id === id)
      if (job) job.status = status
    },

    addCandidate(candidate: {
      name: string
      email: string
      experience: string
      role?: string
      position?: string
      phone?: string
      location?: string
      status?: string
      score?: number
    }) {
      const date = today()
      const created: HireFlowCandidate = {
        id: Date.now(),
        name: candidate.name.trim(),
        email: candidate.email.trim(),
        phone: candidate.phone ?? '',
        position: candidate.position ?? candidate.role ?? 'Genel',
        role: candidate.role ?? candidate.position ?? 'Genel',
        experience: candidate.experience,
        location: candidate.location ?? '',
        initials: initialsOf(candidate.name),
        color: '#7668e8',
        date,
        status: candidate.status ?? 'Yeni',
        score: candidate.score ?? 0,
        createdAt: date,
      }
      this.candidates.unshift(created)
      return created
    },

    addApplication(
      application: Pick<HireFlowApplication, 'name' | 'email' | 'position'> &
        Partial<Omit<HireFlowApplication, 'id' | 'name' | 'email' | 'position'>>,
    ) {
      const candidate = this.candidates.find((item) => item.id === application.candidateId)
      if (!candidate) return null

      const duplicate = this.applications.some(
        (item) => item.candidateId === candidate.id && item.jobId === application.jobId,
      )
      if (duplicate) return null

      const job =
        this.jobs.find((item) => item.id === application.jobId) ??
        this.jobs.find((item) =>
          item.title.toLocaleLowerCase('tr').includes(candidate.position.toLocaleLowerCase('tr')),
        ) ??
        this.jobs.find((item) => item.status === 'Yayında')

      if (!job) return null

      const created: HireFlowApplication = {
        id: Date.now(),
        candidateId: candidate.id,
        jobId: job.id,
        name: candidate.name,
        initials: candidate.initials,
        position: job.title,
        email: candidate.email,
        date: application.date ?? today(),
        score: application.score ?? candidate.score,
        color: application.color ?? candidate.color ?? '#7c6cf2',
        stage: application.stage ?? 'Yeni',
      }

      this.applications.unshift(created)
      candidate.status = created.stage
      this.syncJobCounts()
      return created
    },

    moveApplication(id: number, stage: ApplicationStage) {
      const application = this.applications.find((item) => item.id === id)
      if (!application) return

      application.stage = stage
      const candidate = this.candidates.find((item) => item.id === application.candidateId)
      if (candidate) candidate.status = stage
    },

    addInterview(interview: {
      candidate: string
      position: string
      date: string
      time: string
      duration: string | number
      type: string
      interviewer: string
      candidateId?: number
      initials?: string
      status?: InterviewStatus
    }) {
      const candidate = this.candidates.find((item) => item.id === interview.candidateId)
      if (!candidate) return null

      const created: HireFlowInterview = {
        id: Date.now(),
        candidateId: candidate.id,
        candidate: candidate.name,
        initials: candidate.initials,
        position: candidate.position,
        date: interview.date,
        time: interview.time,
        duration: interview.duration,
        type: interview.type,
        interviewer: interview.interviewer.trim(),
        status: interview.status ?? 'Planlandı',
      }
      this.interviews.unshift(created)
      return created
    },

    cancelInterview(id: number) {
      const interview = this.interviews.find((item) => item.id === id)
      if (interview) interview.status = 'İptal'
    },

    addEvaluation(evaluation: Omit<HireFlowEvaluation, 'id' | 'date' | 'name' | 'initials' | 'position'>) {
      const candidate = this.candidates.find((item) => item.id === evaluation.candidateId)
      if (!candidate) return null

      const scores = [evaluation.technical, evaluation.communication, evaluation.problemSolving, evaluation.culture]
      if (scores.some((score) => !Number.isFinite(score) || score < 0 || score > 100)) return null

      const created: HireFlowEvaluation = {
        ...evaluation,
        id: Date.now(),
        name: candidate.name,
        initials: candidate.initials,
        position: candidate.position,
        date: new Date().toLocaleDateString('tr-TR', { day: '2-digit', month: 'short', year: 'numeric' }),
      }

      this.evaluations.unshift(created)
      const score = Math.round(scores.reduce((sum, value) => sum + value, 0) / scores.length)
      candidate.score = score

      this.applications
        .filter((application) => application.candidateId === candidate.id)
        .forEach((application) => {
          application.score = score
        })

      return created
    },

    addDepartment(department: Pick<HireFlowDepartment, 'name' | 'description' | 'manager' | 'employees'>) {
      if (
        this.departments.some(
          (item) => item.name.toLocaleLowerCase('tr') === department.name.trim().toLocaleLowerCase('tr'),
        )
      )
        return null

      const colors = ['#7668e8', '#e99a48', '#36a779', '#4c91d9', '#d66b8a', '#37a6ae']
      const created: HireFlowDepartment = {
        id: Date.now(),
        ...department,
        name: department.name.trim(),
        manager: department.manager.trim(),
        description: department.description.trim(),
        initials: initialsOf(department.manager),
        employees: Math.max(0, Number(department.employees) || 0),
        color: colors[this.departments.length % colors.length],
        active: true,
      }
      this.departments.push(created)
      return created
    },

    updateDepartment(id: number, changes: Pick<HireFlowDepartment, 'name' | 'description' | 'manager' | 'employees'>) {
      const department = this.departments.find((item) => item.id === id)
      if (!department) return false

      const duplicate = this.departments.some(
        (item) => item.id !== id && item.name.toLocaleLowerCase('tr') === changes.name.trim().toLocaleLowerCase('tr'),
      )
      if (duplicate) return false

      Object.assign(department, {
        ...changes,
        name: changes.name.trim(),
        manager: changes.manager.trim(),
        description: changes.description.trim(),
        employees: Math.max(0, Number(changes.employees) || 0),
        initials: initialsOf(changes.manager),
      })
      return true
    },

    toggleDepartment(id: number) {
      const department = this.departments.find((item) => item.id === id)
      if (department) department.active = !department.active
    },

    deleteDepartment(id: number) {
      const department = this.departments.find((item) => item.id === id)
      if (!department) return false

      const hasJobs = this.jobs.some((job) => job.department === department.name)
      const hasMembers = this.teamMembers.some((member) => member.department === department.name)
      if (hasJobs || hasMembers) return false

      this.departments = this.departments.filter((item) => item.id !== id)
      return true
    },

    addTeamMember(member: Pick<HireFlowTeamMember, 'name' | 'email' | 'role' | 'department'>) {
      const email = member.email.trim().toLocaleLowerCase('tr')
      if (this.teamMembers.some((item) => item.email.toLocaleLowerCase('tr') === email)) return null
      if (!this.departments.some((item) => item.name === member.department)) return null

      const created: HireFlowTeamMember = {
        id: Date.now(),
        ...member,
        name: member.name.trim(),
        email: member.email.trim(),
        initials: initialsOf(member.name),
        active: true,
        lastActive: 'Henüz giriş yapmadı',
      }
      this.teamMembers.unshift(created)
      return created
    },

    updateTeamMember(id: number, changes: Pick<HireFlowTeamMember, 'name' | 'email' | 'role' | 'department'>) {
      const member = this.teamMembers.find((item) => item.id === id)
      if (!member) return false

      const email = changes.email.trim().toLocaleLowerCase('tr')
      if (this.teamMembers.some((item) => item.id !== id && item.email.toLocaleLowerCase('tr') === email)) return false
      if (!this.departments.some((item) => item.name === changes.department)) return false

      Object.assign(member, {
        ...changes,
        name: changes.name.trim(),
        email: changes.email.trim(),
        initials: initialsOf(changes.name),
      })
      return true
    },

    toggleTeamMember(id: number) {
      const member = this.teamMembers.find((item) => item.id === id)
      if (member) member.active = !member.active
    },

    deleteTeamMember(id: number) {
      this.teamMembers = this.teamMembers.filter((item) => item.id !== id)
    },
  },
})
