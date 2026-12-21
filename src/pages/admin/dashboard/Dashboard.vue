
<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const period = ref('Son 6 ay')

const metrics = [
  { label: 'Aktif İş İlanları', value: '24', change: '+4 yeni ilan', icon: 'work', color: 'blue', trend: '+20%' },
  { label: 'Toplam Aday', value: '1.284', change: 'Geçen aya göre', icon: 'groups', color: 'violet', trend: '+12,8%' },
  { label: 'Yeni Başvurular', value: '186', change: 'Bu ay alınan', icon: 'description', color: 'green', trend: '+18,4%' },
  { label: 'Planlanan Mülakat', value: '32', change: 'Bu hafta', icon: 'event', color: 'orange', trend: '+8,2%' },
]

const applications = [
  { name: 'Zeynep Yılmaz', initials: 'ZY', role: 'Senior Backend Developer', department: 'Yazılım', date: '21 Ara 2026', status: 'İncelemede', color: 'blue' },
  { name: 'Mert Kaya', initials: 'MK', role: 'Frontend Developer', department: 'Yazılım', date: '21 Ara 2026', status: 'Mülakat', color: 'violet' },
  { name: 'Elif Demir', initials: 'ED', role: 'UI/UX Designer', department: 'Tasarım', date: '20 Ara 2026', status: 'Yeni başvuru', color: 'green' },
  { name: 'Can Arslan', initials: 'CA', role: 'Product Manager', department: 'Ürün', date: '19 Ara 2026', status: 'Değerlendirme', color: 'orange' },
  { name: 'Deniz Şahin', initials: 'DŞ', role: 'Data Analyst', department: 'Veri', date: '18 Ara 2026', status: 'İncelemede', color: 'blue' },
]

const interviews = [
  { name: 'Ayşe Çelik', initials: 'AÇ', role: 'Backend Developer', time: '10:30', type: 'Teknik mülakat', color: 'blue' },
  { name: 'Burak Öz', initials: 'BÖ', role: 'Product Designer', time: '13:00', type: 'İK görüşmesi', color: 'violet' },
  { name: 'Selin Aydın', initials: 'SA', role: 'Frontend Developer', time: '15:30', type: 'Teknik mülakat', color: 'green' },
]

const monthlyApplications = [
  { month: 'Tem', count: 95 },
  { month: 'Ağu', count: 130 },
  { month: 'Eyl', count: 118 },
  { month: 'Eki', count: 175 },
  { month: 'Kas', count: 215 },
  { month: 'Ara', count: 186 },
]

const stages = [
  { name: 'Yeni Başvuru', count: 86, color: '#3b82f6' },
  { name: 'İnceleme', count: 62, color: '#8b5cf6' },
  { name: 'Mülakat', count: 32, color: '#f59e0b' },
  { name: 'Değerlendirme', count: 18, color: '#06b6d4' },
  { name: 'Teklif', count: 12, color: '#10b981' },
]

const departments = [
  { name: 'Yazılım', count: 420, color: '#3b82f6', percent: 33 },
  { name: 'Pazarlama', count: 280, color: '#8b5cf6', percent: 22 },
  { name: 'Tasarım', count: 190, color: '#06b6d4', percent: 15 },
  { name: 'Finans', count: 160, color: '#f59e0b', percent: 12 },
  { name: 'Diğer', count: 234, color: '#10b981', percent: 18 },
]

const activities = [
  { title: 'Yeni başvuru alındı', detail: 'Zeynep Yılmaz · Backend Developer', time: '10 dakika önce', icon: 'person_add', color: 'blue' },
  { title: 'Mülakat planlandı', detail: 'Ayşe Çelik · 23 Aralık, 10:30', time: '35 dakika önce', icon: 'event_available', color: 'violet' },
  { title: 'İş ilanı yayınlandı', detail: 'Senior Product Designer', time: '2 saat önce', icon: 'work', color: 'green' },
]

const maxApplications = Math.max(...monthlyApplications.map((item) => item.count))
const totalStageCandidates = stages.reduce((sum, stage) => sum + stage.count, 0)

const chartPoints = computed(() =>
  monthlyApplications.map((item, index) => {
    const x = 35 + index * 106
    const y = 190 - (item.count / maxApplications) * 145
    return `${x},${y}`
  }).join(' '),
)

const chartArea = computed(() => `35,190 ${chartPoints.value} 565,190`)

const departmentGradient = computed(() => {
  let current = 0
  return departments.map((department) => {
    const start = current
    current += department.percent
    return `${department.color} ${start}% ${current}%`
  }).join(', ')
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
        <p class="text-sm text-gray-500">Pazartesi, 21 Aralık 2026</p>
        <h1 class="mt-1 text-2xl font-bold text-gray-900">Genel Bakış</h1>
        <p class="mt-1 text-sm text-gray-500">
          İşe alım süreçlerinizin performansını ve güncel durumunu takip edin.
        </p>
      </div>
      <VaButton color="primary" @click="goToJobs">
        <VaIcon name="add" class="mr-1" />
        Yeni iş ilanı
      </VaButton>
    </div>

    <!-- İstatistik kartları -->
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

    <!-- Başvuru trendi ve departman dağılımı -->
    <div class="grid grid-cols-1 gap-6 xl:grid-cols-3">
      <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm xl:col-span-2">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="font-semibold text-gray-900">Başvuru Analizi</h2>
            <p class="mt-1 text-sm text-gray-500">Aylık başvuru sayısındaki değişim</p>
          </div>
          <VaSelect v-model="period" :options="['Son 6 ay', 'Bu yıl', 'Son 30 gün']" class="w-36" />
        </div>

        <div class="mt-5">
          <div class="flex items-end gap-3">
            <p class="text-3xl font-bold text-gray-900">186</p>
            <span class="mb-1 text-sm font-medium text-green-600">↑ %18,4</span>
          </div>
          <p class="mt-1 text-xs text-gray-400">Bu ayki toplam başvuru</p>
        </div>

        <div class="mt-4 w-full overflow-hidden">
          <svg viewBox="0 0 600 230" class="w-full" role="img" aria-label="Aylara göre başvuru trendi grafiği">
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
                :cx="35 + index * 106"
                :cy="190 - (item.count / maxApplications) * 145"
                r="5"
                fill="#ffffff"
                stroke="#3b82f6"
                stroke-width="3"
              />
              <text :x="35 + index * 106" y="218" text-anchor="middle" fill="#9ca3af" font-size="12">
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
              <span class="text-2xl font-bold text-gray-900">1.284</span>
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
        </div>
      </section>
    </div>

    <!-- İşe alım hunisi -->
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
          <p class="mt-2 text-xs text-gray-400">
            {{ Math.round((stage.count / totalStageCandidates) * 100) }}% aday
          </p>
        </div>
      </div>
    </section>

    <!-- Son başvurular ve mülakatlar -->
    <div class="grid grid-cols-1 gap-6 xl:grid-cols-3">
      <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm xl:col-span-2">
        <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="font-semibold text-gray-900">Son Başvurular</h2>
            <p class="mt-1 text-sm text-gray-500">Sisteme eklenen son aday başvuruları</p>
          </div>
          <button class="text-sm font-medium text-primary hover:underline" @click="goToApplications">
            Tümünü gör
          </button>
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
              <tr v-for="item in applications" :key="item.name" class="border-b border-gray-50 last:border-0">
                <td class="py-4">
                  <div class="flex items-center gap-3">
                    <div class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-gray-100 text-xs font-semibold text-gray-600">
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
                  <span class="rounded-full px-3 py-1 text-xs font-medium" :class="{
                    'bg-blue-50 text-blue-700': item.color === 'blue',
                    'bg-violet-50 text-violet-700': item.color === 'violet',
                    'bg-green-50 text-green-700': item.color === 'green',
                    'bg-orange-50 text-orange-700': item.color === 'orange',
                  }">{{ item.status }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
        <div class="mb-5 flex items-center justify-between gap-2">
          <div>
            <h2 class="font-semibold text-gray-900">Yaklaşan Mülakatlar</h2>
            <p class="mt-1 text-sm text-gray-500">Bugünün görüşme takvimi</p>
          </div>
          <button class="text-sm font-medium text-primary hover:underline" @click="goToInterviews">
            Takvim
          </button>
        </div>

        <div class="space-y-5">
          <div v-for="item in interviews" :key="item.name" class="flex gap-3">
            <div class="flex h-12 w-14 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-sm font-bold text-primary">
              {{ item.time }}
            </div>
            <div class="min-w-0 flex-1">
              <div class="flex items-center gap-2">
                <div class="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-gray-100 text-xs font-semibold text-gray-600">
                  {{ item.initials }}
                </div>
                <p class="truncate text-sm font-semibold text-gray-800">{{ item.name }}</p>
              </div>
              <p class="mt-1 truncate text-xs text-gray-500">{{ item.role }}</p>
              <p class="mt-1 text-xs text-primary">{{ item.type }}</p>
            </div>
          </div>
        </div>

        <button
          class="mt-6 w-full rounded-lg border border-gray-200 py-2.5 text-sm font-medium text-gray-600 transition hover:bg-gray-50"
          @click="goToInterviews"
        >
          Tüm mülakatları görüntüle
        </button>
      </section>
    </div>

    <!-- Son aktiviteler -->
    <section class="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <div>
        <h2 class="font-semibold text-gray-900">Son Aktiviteler</h2>
        <p class="mt-1 text-sm text-gray-500">Platformdaki son işlemler</p>
      </div>

      <div class="mt-5 grid grid-cols-1 gap-5 md:grid-cols-3">
        <div v-for="activity in activities" :key="activity.title" class="flex gap-3">
          <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl" :class="`metric-${activity.color}`">
            <VaIcon :name="activity.icon" />
          </div>
          <div class="min-w-0">
            <p class="text-sm font-semibold text-gray-800">{{ activity.title }}</p>
            <p class="mt-1 text-xs text-gray-500">{{ activity.detail }}</p>
            <p class="mt-2 text-xs text-gray-400">{{ activity.time }}</p>
          </div>
        </div>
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
