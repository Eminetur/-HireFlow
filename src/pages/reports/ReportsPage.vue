<script setup lang="ts">
import { computed, ref } from 'vue'
import { useHireFlowStore } from '../../stores/hireflow'

const store = useHireFlowStore()
const period = ref('Son 6 ay')
const monthCount = computed(() => (period.value === 'Son 3 ay' ? 3 : period.value === 'Son 12 ay' ? 12 : 6))

function parseDate(value: string) {
  const date = new Date(`${value}T12:00:00`)
  return Number.isNaN(date.getTime()) ? null : date
}

const startDate = computed(() => {
  const date = new Date()
  date.setDate(1)
  date.setMonth(date.getMonth() - monthCount.value + 1)
  date.setHours(0, 0, 0, 0)
  return date
})

const applicationsInPeriod = computed(() =>
  store.applications.filter((application) => {
    const date = parseDate(application.date)
    return date !== null && date >= startDate.value
  }),
)

const interviewsInPeriod = computed(() =>
  store.interviews.filter((interview) => {
    const date = parseDate(interview.date)
    return date !== null && date >= startDate.value && interview.status === 'Tamamlandı'
  }),
)

const hiredApplications = computed(() =>
  applicationsInPeriod.value.filter((application) => application.stage === 'İşe Alındı'),
)

const report = computed(() => {
  const applications = applicationsInPeriod.value.length
  const hired = hiredApplications.value.length

  return {
    applications,
    hired,
    interviews: interviewsInPeriod.value.length,
    conversion: applications ? Number(((hired / applications) * 100).toFixed(1)) : 0,
    monthly: Array.from({ length: monthCount.value }, (_, index) => {
      const date = new Date(startDate.value)
      date.setMonth(startDate.value.getMonth() + index)
      const key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
      const monthItems = applicationsInPeriod.value.filter((item) => item.date.startsWith(key))

      return {
        month: date.toLocaleDateString('tr-TR', { month: 'short' }),
        applications: monthItems.length,
        hired: monthItems.filter((item) => item.stage === 'İşe Alındı').length,
      }
    }),
  }
})

const pipeline = computed(() =>
  [
    { label: 'Yeni başvuru', stage: 'Yeni', color: '#7668e8' },
    { label: 'Ön değerlendirme', stage: 'İncelemede', color: '#4c91d9' },
    { label: 'Mülakat', stage: 'Mülakat', color: '#e99a48' },
    { label: 'Teklif', stage: 'Teklif', color: '#36a779' },
    { label: 'İşe alındı', stage: 'İşe Alındı', color: '#299765' },
  ].map((item) => ({
    ...item,
    count: applicationsInPeriod.value.filter((application) => application.stage === item.stage).length,
  })),
)

const departments = computed(() =>
  store.departments
    .map((department) => {
      const jobIds = store.jobs.filter((job) => job.department === department.name).map((job) => job.id)
      const items = applicationsInPeriod.value.filter((application) => jobIds.includes(application.jobId))
      const hired = items.filter((application) => application.stage === 'İşe Alındı').length

      return {
        name: department.name,
        applications: items.length,
        hired,
        rate: items.length ? (hired / items.length) * 100 : 0,
      }
    })
    .filter((department) => department.applications > 0),
)

const positions = computed(() => {
  const counts = new Map<string, number>()

  applicationsInPeriod.value.forEach((application) => {
    counts.set(application.position, (counts.get(application.position) ?? 0) + 1)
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
      const job = store.jobs.find((item) => item.id === application.jobId)
      const start = job?.createdAt ? parseDate(job.createdAt) : null
      const end = parseDate(application.date)
      if (!start || !end) return null
      const days = Math.round((end.getTime() - start.getTime()) / 86400000)
      return days >= 0 ? days : null
    })
    .filter((value): value is number => value !== null)

  return durations.length ? Math.round(durations.reduce((sum, value) => sum + value, 0) / durations.length) : 0
})

function exportReport() {
  const rows = [
    ['HireFlow İşe Alım Raporu'],
    ['Dönem', period.value],
    ['Toplam başvuru', report.value.applications],
    ['İşe alınan aday', report.value.hired],
    ['Mülakat', report.value.interviews],
    ['Dönüşüm oranı', `%${report.value.conversion}`],
    [],
    ['Ay', 'Başvuru', 'İşe alım'],
    ...report.value.monthly.map((item) => [item.month, item.applications, item.hired]),
    [],
    ['Departman', 'Başvuru', 'İşe alım', 'Dönüşüm'],
    ...departments.value.map((item) => [item.name, item.applications, item.hired, `%${item.rate.toFixed(1)}`]),
  ]

  const csv = '\uFEFF' + rows.map((row) => row.join(';')).join('\n')
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = 'hireflow-ise-alim-raporu.csv'
  link.click()
  URL.revokeObjectURL(url)
}
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">VERİ VE PERFORMANS</div>
        <h1>Raporlar ve Analitik</h1>
        <p class="subtitle">İşe alım süreçlerinizi ölçün, analiz edin ve daha iyi kararlar alın.</p>
      </div>
      <div class="header-actions">
        <select v-model="period" class="period-select">
          <option>Son 3 ay</option>
          <option>Son 6 ay</option>
          <option>Son 12 ay</option>
        </select>
        <button class="button button-primary" @click="exportReport">↓ CSV dışa aktar</button>
      </div>
    </header>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">▤</span>
        <div>
          <small>Toplam başvuru</small><strong>{{ report.applications.toLocaleString('tr-TR') }}</strong
          ><small class="positive">Seçili dönem</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div>
          <small>İşe alınan aday</small><strong>{{ totalHired }}</strong
          ><small class="positive">Başarılı işe alım</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">◷</span>
        <div>
          <small>Gerçekleşen mülakat</small><strong>{{ report.interviews }}</strong
          ><small>Seçili dönem</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◎</span>
        <div>
          <small>Başvuru dönüşüm oranı</small><strong>%{{ report.conversion }}</strong
          ><small>Başvurudan işe alıma</small>
        </div>
      </article>
    </section>

    <section class="main-grid">
      <article class="panel trend-panel">
        <div class="panel-heading">
          <div>
            <h2>Başvuru ve işe alım trendi</h2>
            <p>Aylık başvuru ve işe alım karşılaştırması</p>
          </div>
          <div class="legend">
            <span><i class="dot purple-dot"></i>Başvuru</span><span><i class="dot green-dot"></i>İşe alım</span>
          </div>
        </div>

        <div class="chart">
          <div class="y-labels"><span>600</span><span>450</span><span>300</span><span>150</span><span>0</span></div>
          <div class="chart-area">
            <div class="grid-lines"><span></span><span></span><span></span><span></span><span></span></div>
            <div class="bar-groups">
              <div v-for="item in report.monthly" :key="item.month" class="bar-group">
                <div class="bars">
                  <div
                    class="bar application-bar"
                    :style="{ height: (item.applications / maxApplications) * 100 + '%' }"
                    :title="`${item.applications} başvuru`"
                  ></div>
                  <div
                    class="bar hired-bar"
                    :style="{ height: (item.hired / maxApplications) * 100 * 8 + '%' }"
                    :title="`${item.hired} işe alım`"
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
            <h2>İşe alım hunisi</h2>
            <p>Adayların süreç dağılımı</p>
          </div>
        </div>
        <div class="funnel">
          <div v-for="(stage, index) in pipeline" :key="stage.label" class="funnel-stage">
            <div class="funnel-info">
              <span>{{ stage.label }}</span
              ><strong>{{ stage.count.toLocaleString('tr-TR') }}</strong>
            </div>
            <div class="funnel-track">
              <span :style="{ width: (stage.count / pipeline[0].count) * 100 + '%', background: stage.color }"></span>
            </div>
            <small v-if="index > 0">%{{ Math.round((stage.count / pipeline[0].count) * 100) }} toplam başvuru</small>
          </div>
        </div>
      </article>
    </section>

    <section class="lower-grid">
      <article class="panel">
        <div class="panel-heading">
          <div>
            <h2>Departman performansı</h2>
            <p>Departmanlara göre işe alım sonuçları</p>
          </div>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>DEPARTMAN</th>
                <th>BAŞVURU</th>
                <th>İŞE ALIM</th>
                <th>DÖNÜŞÜM</th>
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
            </tbody>
          </table>
        </div>
      </article>

      <article class="panel">
        <div class="panel-heading">
          <div>
            <h2>Pozisyonlara göre başvuru</h2>
            <p>En çok başvuru alan pozisyonlar</p>
          </div>
        </div>
        <div class="position-list">
          <div v-for="position in positions" :key="position.name" class="position-item">
            <div class="position-info">
              <span>{{ position.name }}</span
              ><strong>{{ position.count }}</strong>
            </div>
            <div class="position-track">
              <span :style="{ width: position.percentage + '%', background: position.color }"></span>
            </div>
          </div>
        </div>
      </article>
    </section>

    <section class="insight-grid">
      <article class="insight-card">
        <span class="insight-icon purple">◷</span>
        <div>
          <small>Ortalama işe alım süresi</small><strong>{{ averageDays }} gün</strong>
          <p>İlan yayınından teklif kabulüne kadar.</p>
        </div>
      </article>
      <article class="insight-card">
        <span class="insight-icon green">↗</span>
        <div>
          <small>En yüksek işe alım performansı</small><strong>Yazılım Geliştirme</strong>
          <p>Seçili rapor verilerinde öne çıkan departman.</p>
        </div>
      </article>
      <article class="insight-card">
        <span class="insight-icon orange">★</span>
        <div>
          <small>En çok başvuru alan pozisyon</small><strong>Backend Developer</strong>
          <p>Toplam 342 başvuru.</p>
        </div>
      </article>
    </section>
    <p class="footnote">
      Not: Bu ekran portföy demosu için örnek veriler kullanır. Gerçek raporlama, backend entegrasyonu sonrasında
      yapılacaktır.
    </p>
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
