<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { api } from '../../services/hireflow'

const { t, locale } = useI18n()

const period = ref('6')
const loading = ref(true)
const loadError = ref('')

const applications = ref<Awaited<ReturnType<typeof api.applications>>>([])
const jobs = ref<Awaited<ReturnType<typeof api.jobs>>>([])
const departmentsData = ref<Awaited<ReturnType<typeof api.departments>>>([])
const interviews = ref<Awaited<ReturnType<typeof api.interviews>>>([])

const monthCount = computed(() => Number(period.value))

const dateLocale = computed(() => (locale.value === 'tr' ? 'tr-TR' : 'en-GB'))

function formatNumber(value: number) {
  return value.toLocaleString(dateLocale.value)
}

function parseDate(value: string | null | undefined): Date | null {
  if (!value) return null
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? null : date
}

async function loadReports() {
  loading.value = true
  loadError.value = ''

  try {
    applications.value = await api.applications()
    jobs.value = await api.jobs()
    departmentsData.value = await api.departments()
    interviews.value = await api.interviews()
  } catch (error) {
    console.error('Report data could not be loaded:', error)
    loadError.value = t('reportsPage.loadError')
  } finally {
    loading.value = false
  }
}

onMounted(loadReports)

const startDate = computed(() => {
  const date = new Date()
  date.setDate(1)
  date.setMonth(date.getMonth() - monthCount.value + 1)
  date.setHours(0, 0, 0, 0)
  return date
})

const applicationsInPeriod = computed(() =>
  applications.value.filter((application) => {
    const date = parseDate(application.applied_at)
    return date !== null && date >= startDate.value
  }),
)

const interviewsInPeriod = computed(() =>
  interviews.value.filter((interview) => {
    const date = parseDate(interview.scheduled_at)
    return date !== null && date >= startDate.value && interview.status === 'completed'
  }),
)

const hiredApplications = computed(() =>
  applicationsInPeriod.value.filter((application) => application.status === 'hired'),
)

const report = computed(() => {
  const total = applicationsInPeriod.value.length
  const hired = hiredApplications.value.length

  const monthly = Array.from({ length: monthCount.value }, (_, index) => {
    const date = new Date(startDate.value)
    date.setMonth(startDate.value.getMonth() + index)

    const key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
    const monthItems = applicationsInPeriod.value.filter((item) => {
      const appliedDate = parseDate(item.applied_at)
      if (!appliedDate) return false

      const itemKey = `${appliedDate.getFullYear()}-${String(appliedDate.getMonth() + 1).padStart(2, '0')}`
      return itemKey === key
    })

    return {
      month: date.toLocaleDateString(dateLocale.value, { month: 'short' }),
      applications: monthItems.length,
      hired: monthItems.filter((item) => item.status === 'hired').length,
    }
  })

  return {
    applications: total,
    hired,
    interviews: interviewsInPeriod.value.length,
    conversion: total ? Number(((hired / total) * 100).toFixed(1)) : 0,
    monthly,
  }
})

const pipelineStages = computed(() => [
  { label: t('reportsPage.pipeline.new'), status: 'new', color: '#7668e8' },
  { label: t('reportsPage.pipeline.screening'), status: 'screening', color: '#4c91d9' },
  { label: t('reportsPage.pipeline.interview'), status: 'interview', color: '#e99a48' },
  { label: t('reportsPage.pipeline.assessment'), status: 'assessment', color: '#8b83d8' },
  { label: t('reportsPage.pipeline.offer'), status: 'offer', color: '#36a779' },
  { label: t('reportsPage.pipeline.hired'), status: 'hired', color: '#299765' },
])

const pipeline = computed(() =>
  pipelineStages.value.map((item) => ({
    ...item,
    count: applicationsInPeriod.value.filter((application) => application.status === item.status).length,
  })),
)

const pipelineTotal = computed(() => Math.max(1, applicationsInPeriod.value.length))

const localizedDepartmentNames: Record<string, string> = {
  'Yazılım Geliştirme': 'Software Development',
  'Ürün ve Tasarım': 'Product & Design',
  'İnsan Kaynakları': 'Human Resources',
  Pazarlama: 'Marketing',
}

const departments = computed(() =>
  departmentsData.value
    .map((department) => {
      const jobIds = jobs.value.filter((job) => job.department_id === department.id).map((job) => job.id)

      const items = applicationsInPeriod.value.filter((application) => jobIds.includes(application.job_id))
      const hired = items.filter((application) => application.status === 'hired').length

      return {
        name: locale.value === 'gb' ? (localizedDepartmentNames[department.name] ?? department.name) : department.name,
        applications: items.length,
        hired,
        rate: items.length ? (hired / items.length) * 100 : 0,
      }
    })
    .filter((department) => department.applications > 0)
    .sort((a, b) => b.applications - a.applications),
)

const positions = computed(() => {
  const counts = new Map<string, number>()

  applicationsInPeriod.value.forEach((application) => {
    const job = jobs.value.find((item) => item.id === application.job_id)
    if (!job) return

    counts.set(job.title, (counts.get(job.title) ?? 0) + 1)
  })

  const items = [...counts.entries()]
    .map(([name, count]) => ({ name, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 5)

  const max = Math.max(1, ...items.map((item) => item.count))
  const colors = ['#7668e8', '#4c91d9', '#e99a48', '#36a779', '#d66b8a']

  return items.map((item, index) => ({
    ...item,
    percentage: Math.round((item.count / max) * 100),
    color: colors[index],
  }))
})

const maxApplications = computed(() => Math.max(1, ...report.value.monthly.map((item) => item.applications)))

const totalHired = computed(() => report.value.hired)

const averageDays = computed(() => {
  const durations = hiredApplications.value
    .map((application) => {
      const job = jobs.value.find((item) => item.id === application.job_id)
      const start = job ? parseDate(job.created_at) : null
      const end = parseDate(application.applied_at)

      if (!start || !end) return null

      const days = Math.round((end.getTime() - start.getTime()) / 86400000)
      return days >= 0 ? days : null
    })
    .filter((value): value is number => value !== null)

  return durations.length ? Math.round(durations.reduce((sum, value) => sum + value, 0) / durations.length) : null
})

const topDepartment = computed(() => departments.value[0] ?? null)
const topPosition = computed(() => positions.value[0] ?? null)

function exportReport() {
  const rows = [
    [t('reportsPage.csv.title')],
    [t('reportsPage.csv.period'), t(`reportsPage.periods.${period.value}`)],
    [t('reportsPage.csv.applications'), report.value.applications],
    [t('reportsPage.csv.hired'), report.value.hired],
    [t('reportsPage.csv.interviews'), report.value.interviews],
    [t('reportsPage.csv.conversion'), `%${report.value.conversion}`],
    [],
    [t('reportsPage.csv.month'), t('reportsPage.csv.applications'), t('reportsPage.csv.hired')],
    ...report.value.monthly.map((item) => [item.month, item.applications, item.hired]),
    [],
    [
      t('reportsPage.csv.department'),
      t('reportsPage.csv.applications'),
      t('reportsPage.csv.hired'),
      t('reportsPage.csv.conversion'),
    ],
    ...departments.value.map((item) => [item.name, item.applications, item.hired, `%${item.rate.toFixed(1)}`]),
    [],
    [t('reportsPage.csv.position'), t('reportsPage.csv.applications')],
    ...positions.value.map((item) => [item.name, item.count]),
  ]

  const csv =
    '\uFEFF' +
    rows
      .map((row) =>
        row
          .map((cell) => {
            const value = String(cell ?? '')
            return `"${value.replace(/"/g, '""')}"`
          })
          .join(';'),
      )
      .join('\n')

  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')

  link.href = url
  link.download = locale.value === 'tr' ? 'hireflow-ise-alim-raporu.csv' : 'hireflow-recruitment-report.csv'
  link.click()

  URL.revokeObjectURL(url)
}
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">{{ t('reportsPage.eyebrow') }}</div>
        <h1>{{ t('reportsPage.title') }}</h1>
        <p class="subtitle">{{ t('reportsPage.subtitle') }}</p>
      </div>

      <div class="header-actions">
        <select v-model="period" class="period-select">
          <option value="3">{{ t('reportsPage.periods.3') }}</option>
          <option value="6">{{ t('reportsPage.periods.6') }}</option>
          <option value="12">{{ t('reportsPage.periods.12') }}</option>
        </select>
        <button class="button button-primary" :disabled="loading" @click="exportReport">
          ↓ {{ t('reportsPage.export') }}
        </button>
      </div>
    </header>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">▤</span>
        <div>
          <small>{{ t('reportsPage.stats.applications') }}</small>
          <strong>{{ formatNumber(report.applications) }}</strong>
          <small class="positive">{{ t('reportsPage.stats.selectedPeriod') }}</small>
        </div>
      </article>

      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div>
          <small>{{ t('reportsPage.stats.hired') }}</small>
          <strong>{{ formatNumber(totalHired) }}</strong>
          <small class="positive">{{ t('reportsPage.stats.successfulHires') }}</small>
        </div>
      </article>

      <article class="stat-card">
        <span class="stat-icon blue">◷</span>
        <div>
          <small>{{ t('reportsPage.stats.interviews') }}</small>
          <strong>{{ formatNumber(report.interviews) }}</strong>
          <small>{{ t('reportsPage.stats.selectedPeriod') }}</small>
        </div>
      </article>

      <article class="stat-card">
        <span class="stat-icon orange">◎</span>
        <div>
          <small>{{ t('reportsPage.stats.conversion') }}</small>
          <strong>%{{ report.conversion }}</strong>
          <small>{{ t('reportsPage.stats.applicationToHire') }}</small>
        </div>
      </article>
    </section>

    <section class="main-grid">
      <article class="panel trend-panel">
        <div class="panel-heading">
          <div>
            <h2>{{ t('reportsPage.trend.title') }}</h2>
            <p>{{ t('reportsPage.trend.description') }}</p>
          </div>
          <div class="legend">
            <span><i class="dot purple-dot"></i>{{ t('reportsPage.trend.applications') }}</span>
            <span><i class="dot green-dot"></i>{{ t('reportsPage.trend.hired') }}</span>
          </div>
        </div>

        <div class="chart">
          <div class="y-labels">
            <span>{{ maxApplications }}</span>
            <span>{{ Math.round(maxApplications * 0.75) }}</span>
            <span>{{ Math.round(maxApplications * 0.5) }}</span>
            <span>{{ Math.round(maxApplications * 0.25) }}</span>
            <span>0</span>
          </div>

          <div class="chart-area">
            <div class="grid-lines"><span></span><span></span><span></span><span></span><span></span></div>
            <div class="bar-groups">
              <div v-for="item in report.monthly" :key="item.month" class="bar-group">
                <div class="bars">
                  <div
                    class="bar application-bar"
                    :style="{ height: (item.applications / maxApplications) * 100 + '%' }"
                    :title="`${item.applications} ${t('reportsPage.trend.applications')}`"
                  ></div>
                  <div
                    class="bar hired-bar"
                    :style="{ height: (item.hired / maxApplications) * 100 + '%' }"
                    :title="`${item.hired} ${t('reportsPage.trend.hired')}`"
                  ></div>
                </div>
                <small>{{ item.month }}</small>
              </div>
            </div>
          </div>
        </div>
      </article>

      <article class="panel hiring-panel">
        <div class="panel-heading">
          <div>
            <h2>{{ t('reportsPage.funnel.title') }}</h2>
            <p>{{ t('reportsPage.funnel.description') }}</p>
          </div>
        </div>

        <div class="funnel">
          <div v-for="stage in pipeline" :key="stage.status" class="funnel-stage">
            <div class="funnel-info">
              <span>{{ stage.label }}</span>
              <strong>{{ formatNumber(stage.count) }}</strong>
            </div>
            <div class="funnel-track">
              <span
                :style="{
                  width: (stage.count / pipelineTotal) * 100 + '%',
                  background: stage.color,
                }"
              ></span>
            </div>
            <small>
              %{{ Math.round((stage.count / pipelineTotal) * 100) }}
              {{ t('reportsPage.funnel.totalApplications') }}
            </small>
          </div>
        </div>
      </article>
    </section>

    <section class="lower-grid">
      <article class="panel">
        <div class="panel-heading">
          <div>
            <h2>{{ t('reportsPage.departments.title') }}</h2>
            <p>{{ t('reportsPage.departments.description') }}</p>
          </div>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>{{ t('reportsPage.table.department') }}</th>
                <th>{{ t('reportsPage.table.applications') }}</th>
                <th>{{ t('reportsPage.table.hired') }}</th>
                <th>{{ t('reportsPage.table.conversion') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="department in departments" :key="department.name">
                <td>
                  <strong>{{ department.name }}</strong>
                </td>
                <td>{{ department.applications }}</td>
                <td>{{ department.hired }}</td>
                <td>
                  <span class="rate">%{{ department.rate.toFixed(1) }}</span>
                </td>
              </tr>
              <tr v-if="!departments.length">
                <td colspan="4" class="empty-cell">{{ t('reportsPage.departments.empty') }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </article>

      <article class="panel">
        <div class="panel-heading">
          <div>
            <h2>{{ t('reportsPage.positions.title') }}</h2>
            <p>{{ t('reportsPage.positions.description') }}</p>
          </div>
        </div>

        <div class="position-list">
          <div v-for="position in positions" :key="position.name" class="position-item">
            <div class="position-info">
              <span>{{ position.name }}</span>
              <strong>{{ position.count }}</strong>
            </div>
            <div class="position-track">
              <span
                :style="{
                  width: position.percentage + '%',
                  background: position.color,
                }"
              ></span>
            </div>
          </div>
          <p v-if="!positions.length" class="empty-message">
            {{ t('reportsPage.positions.empty') }}
          </p>
        </div>
      </article>
    </section>

    <section class="insight-grid">
      <article class="insight-card">
        <span class="insight-icon purple">◷</span>
        <div>
          <small>{{ t('reportsPage.insights.averageDays') }}</small>
          <strong>
            {{
              averageDays === null ? t('reportsPage.noData') : t('reportsPage.insights.days', { count: averageDays })
            }}
          </strong>
          <p>{{ t('reportsPage.insights.averageDaysDescription') }}</p>
        </div>
      </article>

      <article class="insight-card">
        <span class="insight-icon green">↗</span>
        <div>
          <small>{{ t('reportsPage.insights.topDepartment') }}</small>
          <strong>{{ topDepartment?.name || t('reportsPage.noData') }}</strong>
          <p>{{ t('reportsPage.insights.applicationCount', { count: topDepartment?.applications ?? 0 }) }}</p>
        </div>
      </article>

      <article class="insight-card">
        <span class="insight-icon orange">★</span>
        <div>
          <small>{{ t('reportsPage.insights.topPosition') }}</small>
          <strong>{{ topPosition?.name || t('reportsPage.noData') }}</strong>
          <p>{{ t('reportsPage.insights.applicationCount', { count: topPosition?.count ?? 0 }) }}</p>
        </div>
      </article>
    </section>

    <p v-if="loadError" class="footnote error-message">{{ loadError }}</p>
    <p v-else-if="loading" class="footnote">{{ t('reportsPage.loading') }}</p>
    <p v-else class="footnote">{{ t('reportsPage.footnote') }}</p>
  </main>
</template>

<style scoped>
.page {
  padding: 8px 4px 32px;
  color: var(--va-text-primary);
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 25px;
}
.eyebrow {
  font-size: 10px;
  letter-spacing: 1.5px;
  font-weight: 800;
  color: #8b83d8;
  margin-bottom: 8px;
}
h1 {
  font-size: 27px;
  font-weight: 750;
  margin: 0 0 7px;
}
.subtitle,
.panel-heading p {
  color: var(--va-text-secondary);
  font-size: 13px;
  margin: 0;
}
.header-actions {
  display: flex;
  gap: 10px;
}
.button {
  border: 0;
  border-radius: 8px;
  padding: 11px 15px;
  font-weight: 650;
  font-size: 12px;
  cursor: pointer;
}
.button-primary {
  background: #7367f0;
  color: white;
}
.button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.period-select {
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 12px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font-size: 12px;
}
.stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}
.stat-card,
.panel,
.insight-card {
  background: var(--va-background-element);
  border: 1px solid var(--va-background-border);
  border-radius: 12px;
}
.stat-card {
  padding: 18px;
  display: flex;
  align-items: center;
  gap: 13px;
}
.stat-icon,
.insight-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  font-size: 20px;
  flex: none;
}
.purple {
  background: #eeeaff;
  color: #7668e8;
}
.blue {
  background: #e8f2ff;
  color: #4388dc;
}
.orange {
  background: #fff1e4;
  color: #e99a48;
}
.green {
  background: #e5f8ee;
  color: #31a66a;
}
.stat-card div {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.stat-card small,
.insight-card small {
  font-size: 11px;
  color: var(--va-text-secondary);
}
.stat-card strong {
  font-size: 22px;
}
.positive {
  color: #26945c !important;
}
.main-grid,
.lower-grid {
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}
.panel {
  padding: 20px;
  min-width: 0;
}
.panel-heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 22px;
}
.panel-heading h2 {
  font-size: 15px;
  margin: 0 0 5px;
}
.legend {
  display: flex;
  gap: 13px;
  font-size: 10px;
  color: var(--va-text-secondary);
}
.legend span {
  display: flex;
  align-items: center;
  gap: 5px;
}
.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}
.purple-dot {
  background: #7668e8;
}
.green-dot {
  background: #36a779;
}
.chart {
  height: 235px;
  display: flex;
  gap: 12px;
}
.y-labels {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  color: var(--va-text-secondary);
  font-size: 9px;
  padding-bottom: 22px;
}
.chart-area {
  position: relative;
  flex: 1;
  min-width: 0;
}
.grid-lines {
  position: absolute;
  inset: 0 0 22px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.grid-lines span {
  border-top: 1px dashed var(--va-background-border);
}
.bar-groups {
  position: absolute;
  inset: 0 0 0;
  display: flex;
  justify-content: space-around;
  align-items: stretch;
}
.bar-group {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  flex: 1;
  min-width: 0;
}
.bars {
  height: calc(100% - 22px);
  display: flex;
  align-items: flex-end;
  gap: 5px;
  width: 70%;
  justify-content: center;
}
.bar {
  width: 35%;
  min-width: 5px;
  border-radius: 4px 4px 0 0;
  z-index: 1;
  transition: height 0.3s;
}
.application-bar {
  background: #7668e8;
}
.hired-bar {
  background: #36a779;
}
.bar-group small {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.funnel {
  display: flex;
  flex-direction: column;
  gap: 13px;
}
.funnel-info,
.position-info {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  font-size: 11px;
  margin-bottom: 7px;
}
.funnel-info strong,
.position-info strong {
  font-size: 11px;
}
.funnel-track,
.position-track {
  height: 8px;
  background: var(--va-background-secondary);
  border-radius: 20px;
  overflow: hidden;
}
.funnel-track span,
.position-track span {
  display: block;
  height: 100%;
  border-radius: 20px;
}
.funnel-stage > small {
  display: block;
  text-align: right;
  font-size: 9px;
  color: var(--va-text-secondary);
  margin-top: 4px;
}
.table-wrap {
  overflow-x: auto;
}
table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
  white-space: nowrap;
}
th {
  font-size: 9px;
  letter-spacing: 0.5px;
  color: var(--va-text-secondary);
  font-weight: 700;
  padding: 11px 8px;
  border-bottom: 1px solid var(--va-background-border);
}
td {
  font-size: 11px;
  padding: 14px 8px;
  border-bottom: 1px solid var(--va-background-border);
}
td strong {
  font-size: 11px;
}
.rate {
  background: #e5f8ee;
  color: #26945c;
  padding: 5px 8px;
  border-radius: 20px;
  font-size: 10px;
  font-weight: 750;
}
.position-list {
  display: flex;
  flex-direction: column;
  gap: 19px;
}
.position-info {
  margin-bottom: 8px;
}
.insight-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}
.insight-card {
  display: flex;
  align-items: flex-start;
  gap: 13px;
  padding: 17px;
}
.insight-card div {
  display: flex;
  flex-direction: column;
  gap: 5px;
  min-width: 0;
}
.insight-card strong {
  font-size: 16px;
}
.insight-card p {
  font-size: 10px;
  color: var(--va-text-secondary);
  margin: 0;
  line-height: 1.5;
}
.footnote {
  font-size: 10px;
  color: var(--va-text-secondary);
  margin: 17px 2px;
}
.error-message {
  color: #d64b4b;
}
.empty-cell,
.empty-message {
  color: var(--va-text-secondary);
  font-size: 11px;
  text-align: center;
  padding: 20px 8px;
}
@media (max-width: 1000px) {
  .stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .main-grid,
  .lower-grid {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 650px) {
  .page-header {
    align-items: flex-start;
    flex-direction: column;
  }
  .header-actions {
    width: 100%;
  }
  .header-actions > * {
    flex: 1;
    height: 40px;
  }
  .insight-grid {
    grid-template-columns: 1fr;
  }
  .panel {
    padding: 14px;
  }
  .legend {
    flex-direction: column;
    gap: 5px;
  }
}
</style>
