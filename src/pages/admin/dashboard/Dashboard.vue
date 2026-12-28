<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import {
  api,
  type Job,
  type Candidate,
  type Application,
  type Interview,
  type Department,
} from '../../../services/hireflow'

const router = useRouter()
const { t, locale } = useI18n()

const period = ref('last6')
const jobs = ref<Job[]>([])
const candidates = ref<Candidate[]>([])
const applicationRecords = ref<Application[]>([])
const interviewRecords = ref<Interview[]>([])
const departmentRecords = ref<Department[]>([])

const stats = ref({
  total_jobs: 0,
  active_jobs: 0,
  total_candidates: 0,
  total_applications: 0,
  hired_candidates: 0,
  pending_applications: 0,
  upcoming_interviews: 0,
})

const loading = ref(true)
const loadError = ref('')

async function loadDashboard() {
  loading.value = true
  loadError.value = ''

  try {
    const [dashboardData, jobData, candidateData, applicationData, interviewData, departmentData] = await Promise.all([
      api.dashboard(),
      api.jobs(),
      api.candidates(),
      api.applications(),
      api.interviews(),
      api.departments(),
    ])

    stats.value = {
      total_jobs: dashboardData.total_jobs ?? 0,
      active_jobs: dashboardData.active_jobs ?? 0,
      total_candidates: dashboardData.total_candidates ?? 0,
      total_applications: dashboardData.total_applications ?? 0,
      hired_candidates: dashboardData.hired_candidates ?? 0,
      pending_applications: dashboardData.pending_applications ?? 0,
      upcoming_interviews: dashboardData.upcoming_interviews ?? 0,
    }

    jobs.value = jobData
    candidates.value = candidateData
    applicationRecords.value = applicationData
    interviewRecords.value = interviewData
    departmentRecords.value = departmentData
  } catch (error) {
    console.error('Dashboard verileri yüklenemedi:', error)
    loadError.value = error instanceof Error ? error.message : 'Dashboard verileri yüklenirken bir hata oluştu.'
  } finally {
    loading.value = false
  }
}

onMounted(loadDashboard)

const periodOptions = computed(() => [
  { text: t('dashboard.last6Months'), value: 'last6' },
  { text: t('dashboard.thisYear'), value: 'year' },
  { text: t('dashboard.last30Days'), value: 'last30' },
])

function parseDate(value: string | null | undefined) {
  if (!value) return new Date(Number.NaN)

  if (/^\d{4}-\d{2}-\d{2}/.test(value)) {
    const [year, month, day] = value.slice(0, 10).split('-').map(Number)
    return new Date(year, month - 1, day)
  }

  return new Date(value)
}

function formatDate(value: string) {
  const date = parseDate(value)

  if (Number.isNaN(date.getTime())) return value

  return date.toLocaleDateString(locale.value === 'gb' ? 'en-GB' : 'tr-TR', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

function initials(name: string) {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0] ?? '')
    .join('')
    .toLocaleUpperCase('tr-TR')
}

const today = computed(() =>
  new Date().toLocaleDateString(locale.value === 'gb' ? 'en-GB' : 'tr-TR', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }),
)

const currentMonthApplications = computed(() => {
  const now = new Date()

  return applicationRecords.value.filter((item) => {
    const date = parseDate(item.applied_at)
    return date.getFullYear() === now.getFullYear() && date.getMonth() === now.getMonth()
  }).length
})

const previousMonthApplications = computed(() => {
  const now = new Date()
  const previousMonth = new Date(now.getFullYear(), now.getMonth() - 1, 1)

  return applicationRecords.value.filter((item) => {
    const date = parseDate(item.applied_at)
    return date.getFullYear() === previousMonth.getFullYear() && date.getMonth() === previousMonth.getMonth()
  }).length
})

const applicationGrowth = computed(() => {
  const current = currentMonthApplications.value
  const previous = previousMonthApplications.value

  if (previous === 0) {
    return current > 0 ? t('dashboard.newApplicationsGrowth') : '%0'
  }

  const percentage = Math.round(((current - previous) / previous) * 100)

  return `${percentage > 0 ? '↑' : percentage < 0 ? '↓' : ''} %${Math.abs(percentage)}`
})

const metrics = computed(() => [
  {
    label: t('dashboard.activeJobs'),
    value: stats.value.active_jobs.toLocaleString(locale.value === 'en' ? 'en-GB' : 'tr-TR'),
    change: t('dashboard.publishedJobs'),
    icon: 'work',
    color: 'blue',
    trend: t('dashboard.current'),
  },
  {
    label: t('dashboard.totalCandidates'),
    value: stats.value.total_candidates.toLocaleString(locale.value === 'en' ? 'en-GB' : 'tr-TR'),
    change: t('dashboard.candidateRecords'),
    icon: 'groups',
    color: 'violet',
    trend: t('dashboard.current'),
  },
  {
    label: t('dashboard.newApplications'),
    value: applicationRecords.value
      .filter((item) => item.status === 'new')
      .length.toLocaleString(locale.value === 'en' ? 'en-GB' : 'tr-TR'),
    change: t('dashboard.newStage'),
    icon: 'description',
    color: 'green',
    trend: t('dashboard.current'),
  },
  {
    label: t('dashboard.plannedInterviews'),
    value: interviewRecords.value
      .filter((item) => {
        return item.status === 'scheduled' && parseDate(item.scheduled_at).getTime() >= Date.now()
      })
      .length.toLocaleString(locale.value === 'en' ? 'en-GB' : 'tr-TR'),
    change: t('dashboard.upcomingMeetings'),
    icon: 'event',
    color: 'orange',
    trend: t('dashboard.current'),
  },
])

const statusLabels: Record<string, string> = {
  new: 'Yeni',
  screening: 'İncelemede',
  interview: 'Mülakat',
  assessment: 'Değerlendirme',
  offer: 'Teklif',
  hired: 'İşe Alındı',
  rejected: 'Reddedildi',
}

function translateStage(status: string) {
  const keys: Record<string, string> = {
    new: 'dashboard.newStatus',
    screening: 'dashboard.inReview',
    interview: 'dashboard.interview',
    offer: 'dashboard.offer',
    hired: 'dashboard.hiredStatus',
  }

  return keys[status] ? t(keys[status]) : (statusLabels[status] ?? status)
}

const applications = computed(() =>
  [...applicationRecords.value]
    .sort((a, b) => parseDate(b.applied_at).getTime() - parseDate(a.applied_at).getTime())
    .slice(0, 5)
    .map((item) => {
      const candidate = candidates.value.find((person) => person.id === item.candidate_id)
      const job = jobs.value.find((position) => position.id === item.job_id)
      const department = departmentRecords.value.find((entry) => entry.id === job?.department_id)

      const colors: Record<string, string> = {
        new: 'blue',
        screening: 'violet',
        interview: 'orange',
        assessment: 'violet',
        offer: 'green',
        hired: 'green',
        rejected: 'orange',
      }

      const name = candidate?.full_name ?? '—'

      return {
        id: item.id,
        name,
        initials: initials(name),
        role: job?.title ?? '—',
        department: department?.name ?? t('dashboard.general'),
        date: formatDate(item.applied_at),
        status: item.status,
        color: colors[item.status] ?? 'blue',
      }
    }),
)

const interviews = computed(() => {
  const now = Date.now()

  return interviewRecords.value
    .filter((item) => item.status === 'scheduled' && parseDate(item.scheduled_at).getTime() >= now)
    .sort((a, b) => parseDate(a.scheduled_at).getTime() - parseDate(b.scheduled_at).getTime())
    .slice(0, 3)
    .map((item) => {
      const application = applicationRecords.value.find((entry) => entry.id === item.application_id)
      const candidate = candidates.value.find((entry) => entry.id === application?.candidate_id)
      const job = jobs.value.find((entry) => entry.id === application?.job_id)
      const date = parseDate(item.scheduled_at)

      return {
        id: item.id,
        name: candidate?.full_name ?? '—',
        initials: initials(candidate?.full_name ?? '?'),
        role: job?.title ?? '—',
        time: Number.isNaN(date.getTime())
          ? '--:--'
          : date.toLocaleTimeString(locale.value === 'gb' ? 'en-GB' : 'tr-TR', { hour: '2-digit', minute: '2-digit' }),
        type: item.interview_type,
      }
    })
})

const monthlyApplications = computed(() => {
  const now = new Date()

  if (period.value === 'last30') {
    const start = new Date(now)
    start.setDate(start.getDate() - 29)

    return Array.from({ length: 5 }, (_, index) => {
      const bucketStart = new Date(start)
      bucketStart.setDate(start.getDate() + index * 7)

      const bucketEnd = new Date(bucketStart)
      bucketEnd.setDate(bucketEnd.getDate() + 6)
      bucketEnd.setHours(23, 59, 59, 999)

      const count = applicationRecords.value.filter((item) => {
        const date = parseDate(item.applied_at)
        return date >= bucketStart && date <= bucketEnd && date <= now
      }).length

      return {
        month: bucketStart.toLocaleDateString(locale.value === 'gb' ? 'en-GB' : 'tr-TR', {
          day: '2-digit',
          month: 'short',
        }),
        count,
      }
    })
  }

  const monthCount = period.value === 'year' ? 12 : 6
  const firstMonth = period.value === 'year' ? 0 : now.getMonth() - 5

  return Array.from({ length: monthCount }, (_, index) => {
    const date = new Date(now.getFullYear(), firstMonth + index, 1)

    const count = applicationRecords.value.filter((item) => {
      const applicationDate = parseDate(item.applied_at)

      return applicationDate.getFullYear() === date.getFullYear() && applicationDate.getMonth() === date.getMonth()
    }).length

    return {
      month: date.toLocaleDateString(locale.value === 'gb' ? 'en-GB' : 'tr-TR', { month: 'short' }),
      count,
    }
  })
})

const stages = computed(() => {
  const definitions = [
    { status: 'new', name: t('dashboard.newStageName'), color: '#3b82f6' },
    { status: 'screening', name: t('dashboard.review'), color: '#8b5cf6' },
    { status: 'interview', name: t('dashboard.interview'), color: '#f59e0b' },
    { status: 'assessment', name: statusLabels.assessment, color: '#6366f1' },
    { status: 'offer', name: t('dashboard.offer'), color: '#06b6d4' },
    { status: 'hired', name: t('dashboard.hired'), color: '#10b981' },
    { status: 'rejected', name: statusLabels.rejected, color: '#ef4444' },
  ]

  return definitions.map((stage) => ({
    ...stage,
    count: applicationRecords.value.filter((item) => item.status === stage.status).length,
  }))
})

const departments = computed(() => {
  const colors = ['#3b82f6', '#8b5cf6', '#06b6d4', '#f59e0b', '#10b981']
  const counts = new Map<string, number>()

  applicationRecords.value.forEach((application) => {
    const job = jobs.value.find((item) => item.id === application.job_id)
    const department = departmentRecords.value.find((item) => item.id === job?.department_id)
    const name = department?.name ?? t('dashboard.other')

    counts.set(name, (counts.get(name) ?? 0) + 1)
  })

  return Array.from(counts.entries()).map(([name, count], index) => ({
    name,
    count,
    color: colors[index % colors.length],
    percent: applicationRecords.value.length ? (count / applicationRecords.value.length) * 100 : 0,
  }))
})

const activities = computed(() => {
  const applicationActivities = [...applicationRecords.value]
    .sort((a, b) => parseDate(b.applied_at).getTime() - parseDate(a.applied_at).getTime())
    .slice(0, 2)
    .map((item) => {
      const candidate = candidates.value.find((entry) => entry.id === item.candidate_id)
      const job = jobs.value.find((entry) => entry.id === item.job_id)

      return {
        id: `application-${item.id}`,
        title: t('dashboard.applicationRecord'),
        detail: `${candidate?.full_name ?? '—'} · ${job?.title ?? '—'}`,
        time: formatDate(item.applied_at),
        icon: 'person_add',
        color: 'blue',
        timestamp: parseDate(item.applied_at).getTime(),
      }
    })

  const jobActivities = [...jobs.value]
    .sort((a, b) => parseDate(b.created_at).getTime() - parseDate(a.created_at).getTime())
    .slice(0, 1)
    .map((item) => ({
      id: `job-${item.id}`,
      title: t('dashboard.jobPosting'),
      detail: item.title,
      time: formatDate(item.created_at),
      icon: 'work',
      color: 'green',
      timestamp: parseDate(item.created_at).getTime(),
    }))

  return [...applicationActivities, ...jobActivities].sort((a, b) => b.timestamp - a.timestamp)
})

const maxApplications = computed(() => Math.max(1, ...monthlyApplications.value.map((item) => item.count)))

const totalStageCandidates = computed(() =>
  Math.max(
    1,
    stages.value.reduce((sum, stage) => sum + stage.count, 0),
  ),
)

function chartX(index: number) {
  const count = monthlyApplications.value.length
  return count <= 1 ? 300 : 35 + index * (530 / (count - 1))
}

function chartY(count: number) {
  return 190 - (count / maxApplications.value) * 145
}

const chartPoints = computed(() =>
  monthlyApplications.value.map((item, index) => `${chartX(index)},${chartY(item.count)}`).join(' '),
)

const chartArea = computed(() => `35,190 ${chartPoints.value} 565,190`)

const departmentGradient = computed(() => {
  if (!departments.value.length) return '#e5e7eb 0% 100%'

  let current = 0

  return departments.value
    .map((department) => {
      const start = current
      current += department.percent
      return `${department.color} ${start}% ${current}%`
    })
    .join(', ')
})

function goToJobs() {
  router.push('/jobs')
}

function goToApplications() {
  router.push('/applications')
}

function goToInterviews() {
  router.push('/interviews')
}
</script>

<template>
  <div class="dashboard space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <p class="text-sm text-gray-500">{{ today }}</p>
        <h1 class="mt-1 text-2xl font-bold text-gray-900">{{ t('dashboard.overview') }}</h1>
        <p class="mt-1 text-sm text-gray-500">{{ t('dashboard.description') }}</p>
      </div>
      <VaButton color="primary" @click="goToJobs">
        <VaIcon name="add" class="mr-1" />
        {{ t('dashboard.newJob') }}
      </VaButton>
    </div>

    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <div
        v-for="metric in metrics"
        :key="metric.label"
        class="metric-card rounded-xl border border-gray-200 bg-white p-5 shadow-sm"
      >
        <div class="flex items-center justify-between">
          <p class="text-sm font-medium text-gray-500">{{ metric.label }}</p>
          <div class="flex h-11 w-11 items-center justify-center rounded-xl" :class="`metric-${metric.color}`">
            <VaIcon :name="metric.icon" size="large" />
          </div>
        </div>
        <div class="mt-4 flex items-end justify-between gap-2">
          <p class="text-3xl font-bold tracking-tight text-gray-900">{{ metric.value }}</p>
          <span class="rounded-full bg-green-50 px-2 py-1 text-xs font-semibold text-green-700">
            {{ metric.trend }}
          </span>
        </div>
        <p class="mt-2 text-xs text-gray-400">{{ metric.change }}</p>
      </div>
    </div>

    <div class="grid grid-cols-1 gap-6 xl:grid-cols-3">
      <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm xl:col-span-2">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="font-semibold text-gray-900">{{ t('dashboard.applicationAnalysis') }}</h2>
            <p class="mt-1 text-sm text-gray-500">{{ t('dashboard.applicationChange') }}</p>
          </div>
          <VaSelect v-model="period" :options="periodOptions" class="w-36" />
        </div>

        <div class="mt-5">
          <div class="flex items-end gap-3">
            <p class="text-3xl font-bold text-gray-900">{{ currentMonthApplications }}</p>
            <span class="mb-1 text-sm font-medium text-green-600">{{ applicationGrowth }}</span>
          </div>
          <p class="mt-1 text-xs text-gray-400">{{ t('dashboard.monthlyTotal') }}</p>
        </div>

        <div class="mt-4 w-full overflow-hidden">
          <svg viewBox="0 0 600 230" class="w-full" role="img" :aria-label="t('dashboard.chartLabel')">
            <defs>
              <linearGradient id="applicationFill" x1="0" x2="0" y1="0" y2="1">
                <stop offset="0%" stop-color="#3b82f6" stop-opacity=".22" />
                <stop offset="100%" stop-color="#3b82f6" stop-opacity="0" />
              </linearGradient>
            </defs>
            <g stroke="#e5e7eb" stroke-dasharray="4 5">
              <line x1="35" y1="45" x2="565" y2="45" />
              <line x1="35" y1="95" x2="565" y2="95" />
              <line x1="35" y1="145" x2="565" y2="145" />
              <line x1="35" y1="190" x2="565" y2="190" />
            </g>
            <polygon :points="chartArea" fill="url(#applicationFill)" />
            <polyline
              :points="chartPoints"
              fill="none"
              stroke="#3b82f6"
              stroke-width="3.5"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <g v-for="(item, index) in monthlyApplications" :key="item.month">
              <circle
                :cx="chartX(index)"
                :cy="chartY(item.count)"
                r="5"
                fill="#ffffff"
                stroke="#3b82f6"
                stroke-width="3"
              />
              <text :x="chartX(index)" y="218" text-anchor="middle" fill="#9ca3af" font-size="12">
                {{ item.month }}
              </text>
            </g>
          </svg>
        </div>
      </section>

      <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
        <div>
          <h2 class="font-semibold text-gray-900">{{ t('dashboard.departmentDistribution') }}</h2>
          <p class="mt-1 text-sm text-gray-500">{{ t('dashboard.departmentDescription') }}</p>
        </div>

        <div class="mt-7 flex justify-center">
          <div class="department-donut" :style="{ background: `conic-gradient(${departmentGradient})` }">
            <div class="department-donut-center">
              <span class="text-2xl font-bold text-gray-900">{{
                candidates.length.toLocaleString(locale === 'en' ? 'en-GB' : 'tr-TR')
              }}</span>
              <span class="mt-1 text-xs text-gray-400">{{ t('dashboard.totalCandidatesShort') }}</span>
            </div>
          </div>
        </div>

        <div class="mt-7 space-y-3">
          <div v-for="department in departments" :key="department.name" class="flex items-center justify-between gap-3">
            <div class="flex min-w-0 items-center gap-2">
              <span class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ backgroundColor: department.color }"></span>
              <span class="truncate text-sm text-gray-600">{{ department.name }}</span>
            </div>
            <span class="text-sm font-semibold text-gray-800">{{ department.count }}</span>
          </div>
          <p v-if="!departments.length" class="text-center text-sm text-gray-400">
            {{ t('dashboard.noDepartmentApplications') }}
          </p>
        </div>
      </section>
    </div>

    <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 class="font-semibold text-gray-900">{{ t('dashboard.hiringFunnel') }}</h2>
          <p class="mt-1 text-sm text-gray-500">{{ t('dashboard.funnelDescription') }}</p>
        </div>
        <button class="text-sm font-medium text-primary hover:underline" @click="goToApplications">
          {{ t('dashboard.allApplications') }}
          <VaIcon name="arrow_forward" size="small" class="ml-1" />
        </button>
      </div>

      <div class="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-5">
        <div v-for="stage in stages" :key="stage.name" class="rounded-xl bg-gray-50 p-4">
          <div class="flex items-center gap-2">
            <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: stage.color }"></span>
            <span class="text-xs font-medium text-gray-500">{{ stage.name }}</span>
          </div>
          <p class="mt-3 text-2xl font-bold text-gray-900">{{ stage.count }}</p>
          <div class="mt-3 h-1.5 overflow-hidden rounded-full bg-gray-200">
            <div
              class="h-full rounded-full"
              :style="{ width: `${(stage.count / totalStageCandidates) * 100}%`, backgroundColor: stage.color }"
            ></div>
          </div>
          <p class="mt-2 text-xs text-gray-400">
            {{ Math.round((stage.count / totalStageCandidates) * 100) }}% {{ t('dashboard.candidatePercent') }}
          </p>
        </div>
      </div>
    </section>

    <div class="grid grid-cols-1 gap-6 xl:grid-cols-3">
      <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm xl:col-span-2">
        <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="font-semibold text-gray-900">{{ t('dashboard.lastApplications') }}</h2>
            <p class="mt-1 text-sm text-gray-500">{{ t('dashboard.lastApplicationsDescription') }}</p>
          </div>
          <button class="text-sm font-medium text-primary hover:underline" @click="goToApplications">
            {{ t('dashboard.viewAll') }}
          </button>
        </div>

        <div class="overflow-x-auto">
          <table class="w-full min-w-[620px] text-left text-sm">
            <thead>
              <tr class="border-b border-gray-100 text-xs uppercase text-gray-400">
                <th class="pb-3 font-medium">{{ t('dashboard.candidate') }}</th>
                <th class="pb-3 font-medium">{{ t('dashboard.position') }}</th>
                <th class="pb-3 font-medium">{{ t('dashboard.date') }}</th>
                <th class="pb-3 font-medium">{{ t('dashboard.status') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in applications" :key="item.id" class="border-b border-gray-50 last:border-0">
                <td class="py-4">
                  <div class="flex items-center gap-3">
                    <div
                      class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-gray-100 text-xs font-semibold text-gray-600"
                    >
                      {{ item.initials }}
                    </div>
                    <div>
                      <p class="font-semibold text-gray-800">{{ item.name }}</p>
                      <p class="mt-0.5 text-xs text-gray-400">{{ item.department }}</p>
                    </div>
                  </div>
                </td>
                <td class="py-4 text-gray-500">{{ item.role }}</td>
                <td class="py-4 text-gray-500">{{ item.date }}</td>
                <td class="py-4">
                  <span
                    class="rounded-full px-3 py-1 text-xs font-medium"
                    :class="{
                      'bg-blue-50 text-blue-700': item.color === 'blue',
                      'bg-violet-50 text-violet-700': item.color === 'violet',
                      'bg-green-50 text-green-700': item.color === 'green',
                      'bg-orange-50 text-orange-700': item.color === 'orange',
                    }"
                  >
                    {{ translateStage(item.status) }}
                  </span>
                </td>
              </tr>
              <tr v-if="!applications.length">
                <td colspan="4" class="py-8 text-center text-sm text-gray-400">{{ t('dashboard.noApplications') }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
        <div class="mb-5 flex items-center justify-between gap-2">
          <div>
            <h2 class="font-semibold text-gray-900">{{ t('dashboard.upcomingInterviews') }}</h2>
            <p class="mt-1 text-sm text-gray-500">{{ t('dashboard.interviewCalendar') }}</p>
          </div>
          <button class="text-sm font-medium text-primary hover:underline" @click="goToInterviews">
            {{ t('dashboard.calendar') }}
          </button>
        </div>

        <div class="space-y-5">
          <div v-for="item in interviews" :key="item.id" class="flex gap-3">
            <div
              class="flex h-12 w-14 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-sm font-bold text-primary"
            >
              {{ item.time }}
            </div>
            <div class="min-w-0 flex-1">
              <div class="flex items-center gap-2">
                <div
                  class="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-gray-100 text-xs font-semibold text-gray-600"
                >
                  {{ item.initials }}
                </div>
                <p class="truncate text-sm font-semibold text-gray-800">{{ item.name }}</p>
              </div>
              <p class="mt-1 truncate text-xs text-gray-500">{{ item.role }}</p>
              <p class="mt-1 text-xs text-primary">{{ item.type }}</p>
            </div>
          </div>
          <p v-if="!interviews.length" class="py-5 text-center text-sm text-gray-400">
            {{ t('dashboard.noUpcomingInterviews') }}
          </p>
        </div>

        <button
          class="mt-6 w-full rounded-lg border border-gray-200 py-2.5 text-sm font-medium text-gray-600 transition hover:bg-gray-50"
          @click="goToInterviews"
        >
          {{ t('dashboard.allInterviews') }}
        </button>
      </section>
    </div>

    <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <div>
        <h2 class="font-semibold text-gray-900">{{ t('dashboard.recentActivities') }}</h2>
        <p class="mt-1 text-sm text-gray-500">{{ t('dashboard.recentActions') }}</p>
      </div>

      <div class="mt-5 grid grid-cols-1 gap-5 md:grid-cols-3">
        <div v-for="activity in activities" :key="activity.id" class="flex gap-3">
          <div
            class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl"
            :class="`metric-${activity.color}`"
          >
            <VaIcon :name="activity.icon" />
          </div>
          <div class="min-w-0">
            <p class="text-sm font-semibold text-gray-800">{{ activity.title }}</p>
            <p class="mt-1 text-xs text-gray-500">{{ activity.detail }}</p>
            <p class="mt-2 text-xs text-gray-400">{{ activity.time }}</p>
          </div>
        </div>
        <p v-if="!activities.length" class="text-sm text-gray-400">{{ t('dashboard.noActivities') }}</p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.metric-blue {
  background: #eff6ff;
  color: #2563eb;
}

.metric-violet {
  background: #f5f3ff;
  color: #7c3aed;
}

.metric-green {
  background: #ecfdf5;
  color: #059669;
}

.metric-orange {
  background: #fff7ed;
  color: #ea580c;
}

.department-donut {
  display: flex;
  width: 190px;
  height: 190px;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
}

.department-donut-center {
  display: flex;
  width: 128px;
  height: 128px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: white;
}

@media (max-width: 640px) {
  .department-donut {
    width: 165px;
    height: 165px;
  }

  .department-donut-center {
    width: 112px;
    height: 112px;
  }
}
</style>
