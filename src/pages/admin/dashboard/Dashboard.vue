<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useHireFlowStore } from '../../../stores/hireflow'

const router = useRouter()
const store = useHireFlowStore()
const period = ref('Son 6 ay')

function parseDate(value: string) {
  if (/^\d{4}-\d{2}-\d{2}/.test(value)) {
    const [year, month, day] = value.slice(0, 10).split('-').map(Number)
    return new Date(year, month - 1, day)
  }

  return new Date(value)
}

function formatDate(value: string) {
  const date = parseDate(value)

  if (Number.isNaN(date.getTime())) return value

  return date.toLocaleDateString('tr-TR', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

const today = computed(() =>
  new Date().toLocaleDateString('tr-TR', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }),
)

const currentMonthApplications = computed(() => {
  const now = new Date()

  return store.applications.filter((item) => {
    const date = parseDate(item.date)
    return date.getFullYear() === now.getFullYear() && date.getMonth() === now.getMonth()
  }).length
})

const previousMonthApplications = computed(() => {
  const now = new Date()
  const previousMonth = new Date(now.getFullYear(), now.getMonth() - 1, 1)

  return store.applications.filter((item) => {
    const date = parseDate(item.date)
    return date.getFullYear() === previousMonth.getFullYear() && date.getMonth() === previousMonth.getMonth()
  }).length
})

const applicationGrowth = computed(() => {
  const current = currentMonthApplications.value
  const previous = previousMonthApplications.value

  if (previous === 0) {
    return current > 0 ? 'Yeni başvurular' : '%0'
  }

  const percentage = Math.round(((current - previous) / previous) * 100)

  return `${percentage > 0 ? '↑' : percentage < 0 ? '↓' : ''} %${Math.abs(percentage)}`
})

const metrics = computed(() => {
  const now = new Date()

  return [
    {
      label: 'Aktif İş İlanları',
      value: String(store.jobs.filter((job) => job.status === 'Yayında').length),
      change: 'Yayındaki ilanlar',
      icon: 'work',
      color: 'blue',
      trend: 'Güncel',
    },
    {
      label: 'Toplam Aday',
      value: store.candidates.length.toLocaleString('tr-TR'),
      change: 'Aday havuzundaki kayıtlar',
      icon: 'groups',
      color: 'violet',
      trend: 'Güncel',
    },
    {
      label: 'Yeni Başvurular',
      value: String(store.applications.filter((item) => item.stage === 'Yeni').length),
      change: 'Yeni aşamasındaki başvurular',
      icon: 'description',
      color: 'green',
      trend: 'Güncel',
    },
    {
      label: 'Planlanan Mülakat',
      value: String(
        store.interviews.filter((item) => {
          const interviewDate = parseDate(item.date)
          return (
            item.status === 'Planlandı' && interviewDate >= new Date(now.getFullYear(), now.getMonth(), now.getDate())
          )
        }).length,
      ),
      change: 'Gelecek görüşmeler',
      icon: 'event',
      color: 'orange',
      trend: 'Güncel',
    },
  ]
})

const applications = computed(() =>
  [...store.applications]
    .sort((a, b) => parseDate(b.date).getTime() - parseDate(a.date).getTime())
    .slice(0, 5)
    .map((item) => {
      const candidate = store.candidates.find((person) => person.id === item.candidateId)
      const job = store.jobs.find((position) => position.title === item.position)

      const colors: Record<string, string> = {
        Yeni: 'blue',
        İncelemede: 'violet',
        Mülakat: 'orange',
        Teklif: 'green',
        'İşe Alındı': 'green',
      }

      return {
        id: item.id,
        name: item.name,
        initials: item.initials,
        role: item.position,
        department: job?.department ?? candidate?.role ?? 'Genel',
        date: formatDate(item.date),
        status: item.stage,
        color: colors[item.stage] ?? 'blue',
      }
    }),
)

const interviews = computed(() => {
  const now = new Date()

  return store.interviews
    .filter((item) => {
      const date = parseDate(item.date)
      const interviewDate = new Date(
        date.getFullYear(),
        date.getMonth(),
        date.getDate(),
        Number(item.time.split(':')[0] ?? 0),
        Number(item.time.split(':')[1] ?? 0),
      )

      return item.status === 'Planlandı' && interviewDate >= now
    })
    .sort((a, b) => `${a.date} ${a.time}`.localeCompare(`${b.date} ${b.time}`))
    .slice(0, 3)
    .map((item) => ({
      id: item.id,
      name: item.candidate,
      initials: item.initials,
      role: item.position,
      time: item.time,
      type: item.type,
    }))
})

const monthlyApplications = computed(() => {
  const now = new Date()

  if (period.value === 'Son 30 gün') {
    const start = new Date(now)
    start.setDate(start.getDate() - 29)

    return Array.from({ length: 5 }, (_, index) => {
      const bucketStart = new Date(start)
      bucketStart.setDate(start.getDate() + index * 7)

      const bucketEnd = new Date(bucketStart)
      bucketEnd.setDate(bucketEnd.getDate() + 6)

      const count = store.applications.filter((item) => {
        const date = parseDate(item.date)
        return date >= bucketStart && date <= bucketEnd && date <= now
      }).length

      return {
        month: bucketStart.toLocaleDateString('tr-TR', { day: '2-digit', month: 'short' }),
        count,
      }
    })
  }

  const monthCount = period.value === 'Bu yıl' ? 12 : 6
  const firstMonth = period.value === 'Bu yıl' ? 0 : now.getMonth() - 5

  return Array.from({ length: monthCount }, (_, index) => {
    const date = new Date(period.value === 'Bu yıl' ? now.getFullYear() : now.getFullYear(), firstMonth + index, 1)

    const count = store.applications.filter((item) => {
      const applicationDate = parseDate(item.date)

      return applicationDate.getFullYear() === date.getFullYear() && applicationDate.getMonth() === date.getMonth()
    }).length

    return {
      month: date.toLocaleDateString('tr-TR', { month: 'short' }),
      count,
    }
  })
})

const stages = computed(() => [
  {
    name: 'Yeni Başvuru',
    count: store.applications.filter((item) => item.stage === 'Yeni').length,
    color: '#3b82f6',
  },
  {
    name: 'İnceleme',
    count: store.applications.filter((item) => item.stage === 'İncelemede').length,
    color: '#8b5cf6',
  },
  {
    name: 'Mülakat',
    count: store.applications.filter((item) => item.stage === 'Mülakat').length,
    color: '#f59e0b',
  },
  {
    name: 'Teklif',
    count: store.applications.filter((item) => item.stage === 'Teklif').length,
    color: '#06b6d4',
  },
  {
    name: 'İşe Alındı',
    count: store.applications.filter((item) => item.stage === 'İşe Alındı').length,
    color: '#10b981',
  },
])

const departments = computed(() => {
  const colors = ['#3b82f6', '#8b5cf6', '#06b6d4', '#f59e0b', '#10b981']
  const counts = new Map<string, number>()

  store.applications.forEach((application) => {
    const job = store.jobs.find((item) => item.title === application.position)
    const department = job?.department ?? 'Diğer'
    counts.set(department, (counts.get(department) ?? 0) + 1)
  })

  return Array.from(counts.entries()).map(([name, count], index) => ({
    name,
    count,
    color: colors[index % colors.length],
    percent: store.applications.length ? (count / store.applications.length) * 100 : 0,
  }))
})

const activities = computed(() => {
  const applicationActivities = store.applications.slice(0, 2).map((item) => ({
    id: `application-${item.id}`,
    title: 'Başvuru kaydı',
    detail: `${item.name} · ${item.position}`,
    time: item.date ? formatDate(item.date) : 'Tarih belirtilmedi',
    icon: 'person_add',
    color: 'blue',
  }))

  const jobActivities = store.jobs.slice(0, 1).map((item) => ({
    id: `job-${item.id}`,
    title: 'İş ilanı',
    detail: item.title,
    time: item.date ? formatDate(item.date) : 'Tarih belirtilmedi',
    icon: 'work',
    color: 'green',
  }))

  return [...applicationActivities, ...jobActivities]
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
  if (!departments.value.length) {
    return '#e5e7eb 0% 100%'
  }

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
        <h1 class="mt-1 text-2xl font-bold text-gray-900">Genel Bakış</h1>
        <p class="mt-1 text-sm text-gray-500">İşe alım süreçlerinizin performansını ve güncel durumunu takip edin.</p>
      </div>
      <VaButton color="primary" @click="goToJobs">
        <VaIcon name="add" class="mr-1" />
        Yeni iş ilanı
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
            <h2 class="font-semibold text-gray-900">Başvuru Analizi</h2>
            <p class="mt-1 text-sm text-gray-500">Başvuru sayısındaki değişim</p>
          </div>
          <VaSelect v-model="period" :options="['Son 6 ay', 'Bu yıl', 'Son 30 gün']" class="w-36" />
        </div>

        <div class="mt-5">
          <div class="flex items-end gap-3">
            <p class="text-3xl font-bold text-gray-900">{{ currentMonthApplications }}</p>
            <span class="mb-1 text-sm font-medium text-green-600">{{ applicationGrowth }}</span>
          </div>
          <p class="mt-1 text-xs text-gray-400">Bu ayki toplam başvuru</p>
        </div>

        <div class="mt-4 w-full overflow-hidden">
          <svg viewBox="0 0 600 230" class="w-full" role="img" aria-label="Başvuru trendi grafiği">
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
          <h2 class="font-semibold text-gray-900">Departman Dağılımı</h2>
          <p class="mt-1 text-sm text-gray-500">Başvuruların departmanlara göre dağılımı</p>
        </div>

        <div class="mt-7 flex justify-center">
          <div class="department-donut" :style="{ background: `conic-gradient(${departmentGradient})` }">
            <div class="department-donut-center">
              <span class="text-2xl font-bold text-gray-900">{{
                store.candidates.length.toLocaleString('tr-TR')
              }}</span>
              <span class="mt-1 text-xs text-gray-400">Toplam aday</span>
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
            Henüz departman başvurusu bulunmuyor.
          </p>
        </div>
      </section>
    </div>

    <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 class="font-semibold text-gray-900">İşe Alım Hunisi</h2>
          <p class="mt-1 text-sm text-gray-500">Adayların mevcut işe alım aşamalarına göre dağılımı</p>
        </div>
        <button class="text-sm font-medium text-primary hover:underline" @click="goToApplications">
          Tüm başvurular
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
          <p class="mt-2 text-xs text-gray-400">{{ Math.round((stage.count / totalStageCandidates) * 100) }}% aday</p>
        </div>
      </div>
    </section>

    <div class="grid grid-cols-1 gap-6 xl:grid-cols-3">
      <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm xl:col-span-2">
        <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="font-semibold text-gray-900">Son Başvurular</h2>
            <p class="mt-1 text-sm text-gray-500">Sisteme eklenen son aday başvuruları</p>
          </div>
          <button class="text-sm font-medium text-primary hover:underline" @click="goToApplications">Tümünü gör</button>
        </div>

        <div class="overflow-x-auto">
          <table class="w-full min-w-[620px] text-left text-sm">
            <thead>
              <tr class="border-b border-gray-100 text-xs uppercase text-gray-400">
                <th class="pb-3 font-medium">Aday</th>
                <th class="pb-3 font-medium">Pozisyon</th>
                <th class="pb-3 font-medium">Tarih</th>
                <th class="pb-3 font-medium">Durum</th>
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
                    {{ item.status }}
                  </span>
                </td>
              </tr>
              <tr v-if="!applications.length">
                <td colspan="4" class="py-8 text-center text-sm text-gray-400">Henüz başvuru bulunmuyor.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
        <div class="mb-5 flex items-center justify-between gap-2">
          <div>
            <h2 class="font-semibold text-gray-900">Yaklaşan Mülakatlar</h2>
            <p class="mt-1 text-sm text-gray-500">Gelecek görüşme takvimi</p>
          </div>
          <button class="text-sm font-medium text-primary hover:underline" @click="goToInterviews">Takvim</button>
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
          <p v-if="!interviews.length" class="py-5 text-center text-sm text-gray-400">Yaklaşan mülakat bulunmuyor.</p>
        </div>

        <button
          class="mt-6 w-full rounded-lg border border-gray-200 py-2.5 text-sm font-medium text-gray-600 transition hover:bg-gray-50"
          @click="goToInterviews"
        >
          Tüm mülakatları görüntüle
        </button>
      </section>
    </div>

    <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <div>
        <h2 class="font-semibold text-gray-900">Son Aktiviteler</h2>
        <p class="mt-1 text-sm text-gray-500">Platformdaki son işlemler</p>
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
        <p v-if="!activities.length" class="text-sm text-gray-400">Henüz aktivite bulunmuyor.</p>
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
