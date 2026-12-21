<script setup lang="ts">
import { computed, ref } from 'vue'

const period = ref('Son 6 ay')

const periods = {
  'Son 3 ay': {
    applications: 842,
    hired: 24,
    interviews: 116,
    conversion: 2.9,
    monthly: [
      { month: 'Eki', applications: 210, hired: 6 },
      { month: 'Kas', applications: 275, hired: 8 },
      { month: 'Ara', applications: 357, hired: 10 },
    ],
  },
  'Son 6 ay': {
    applications: 1846,
    hired: 58,
    interviews: 286,
    conversion: 3.1,
    monthly: [
      { month: 'Tem', applications: 180, hired: 5 },
      { month: 'Ağu', applications: 220, hired: 7 },
      { month: 'Eyl', applications: 245, hired: 8 },
      { month: 'Eki', applications: 310, hired: 9 },
      { month: 'Kas', applications: 386, hired: 13 },
      { month: 'Ara', applications: 505, hired: 16 },
    ],
  },
  'Son 12 ay': {
    applications: 3620,
    hired: 112,
    interviews: 594,
    conversion: 3.1,
    monthly: [
      { month: 'Oca', applications: 220, hired: 7 },
      { month: 'Şub', applications: 245, hired: 8 },
      { month: 'Mar', applications: 260, hired: 9 },
      { month: 'Nis', applications: 275, hired: 8 },
      { month: 'May', applications: 290, hired: 9 },
      { month: 'Haz', applications: 310, hired: 10 },
      { month: 'Tem', applications: 325, hired: 10 },
      { month: 'Ağu', applications: 345, hired: 11 },
      { month: 'Eyl', applications: 360, hired: 11 },
      { month: 'Eki', applications: 375, hired: 12 },
      { month: 'Kas', applications: 395, hired: 13 },
      { month: 'Ara', applications: 420, hired: 14 },
    ],
  },
}

const report = computed(() => periods[period.value as keyof typeof periods])

const pipeline = [
  { label: 'Yeni başvuru', count: 1284, color: '#7668e8' },
  { label: 'Ön değerlendirme', count: 642, color: '#4c91d9' },
  { label: 'Mülakat', count: 286, color: '#e99a48' },
  { label: 'Teklif', count: 96, color: '#36a779' },
  { label: 'İşe alındı', count: 58, color: '#299765' },
]

const departments = [
  { name: 'Yazılım Geliştirme', applications: 520, hired: 21, rate: 4.0 },
  { name: 'Ürün ve Tasarım', applications: 310, hired: 12, rate: 3.9 },
  { name: 'Pazarlama', applications: 280, hired: 9, rate: 3.2 },
  { name: 'Müşteri Başarısı', applications: 240, hired: 8, rate: 3.3 },
  { name: 'İnsan Kaynakları', applications: 180, hired: 5, rate: 2.8 },
]

const positions = [
  { name: 'Backend Developer', count: 342, percentage: 78, color: '#7668e8' },
  { name: 'Frontend Developer', count: 286, percentage: 65, color: '#4c91d9' },
  { name: 'UI/UX Designer', count: 218, percentage: 50, color: '#e99a48' },
  { name: 'Product Manager', count: 176, percentage: 40, color: '#36a779' },
  { name: 'Data Analyst', count: 145, percentage: 33, color: '#d66b8a' },
]

const maxApplications = computed(() => Math.max(...report.value.monthly.map(item => item.applications)))

const totalHired = computed(() => report.value.hired)
const averageDays = computed(() => period.value === 'Son 3 ay' ? 24 : period.value === 'Son 12 ay' ? 29 : 26)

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
    ...report.value.monthly.map(item => [item.month, item.applications, item.hired]),
  ]

  const csv = '\uFEFF' + rows.map(row => row.join(';')).join('\n')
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
        <div><small>Toplam başvuru</small><strong>{{ report.applications.toLocaleString('tr-TR') }}</strong><small class="positive">Seçili dönem</small></div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div><small>İşe alınan aday</small><strong>{{ totalHired }}</strong><small class="positive">Başarılı işe alım</small></div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">◷</span>
        <div><small>Gerçekleşen mülakat</small><strong>{{ report.interviews }}</strong><small>Seçili dönem</small></div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◎</span>
        <div><small>Başvuru dönüşüm oranı</small><strong>%{{ report.conversion }}</strong><small>Başvurudan işe alıma</small></div>
      </article>
    </section>

    <section class="main-grid">
      <article class="panel trend-panel">
        <div class="panel-heading">
          <div><h2>Başvuru ve işe alım trendi</h2><p>Aylık başvuru ve işe alım karşılaştırması</p></div>
          <div class="legend"><span><i class="dot purple-dot"></i>Başvuru</span><span><i class="dot green-dot"></i>İşe alım</span></div>
        </div>

        <div class="chart">
          <div class="y-labels"><span>600</span><span>450</span><span>300</span><span>150</span><span>0</span></div>
          <div class="chart-area">
            <div class="grid-lines"><span></span><span></span><span></span><span></span><span></span></div>
            <div class="bar-groups">
              <div v-for="item in report.monthly" :key="item.month" class="bar-group">
                <div class="bars">
                  <div class="bar application-bar" :style="{ height: (item.applications / maxApplications * 100) + '%' }" :title="`${item.applications} başvuru`"></div>
                  <div class="bar hired-bar" :style="{ height: (item.hired / maxApplications * 100 * 8) + '%' }" :title="`${item.hired} işe alım`"></div>
                </div>
                <small>{{ item.month }}</small>
              </div>
            </div>
          </div>
        </div>
      </article>

      <article class="panel hiring-panel">
        <div class="panel-heading"><div><h2>İşe alım hunisi</h2><p>Adayların süreç dağılımı</p></div></div>
        <div class="funnel">
          <div v-for="(stage, index) in pipeline" :key="stage.label" class="funnel-stage">
            <div class="funnel-info"><span>{{ stage.label }}</span><strong>{{ stage.count.toLocaleString('tr-TR') }}</strong></div>
            <div class="funnel-track"><span :style="{ width: (stage.count / pipeline[0].count * 100) + '%', background: stage.color }"></span></div>
            <small v-if="index > 0">%{{ Math.round(stage.count / pipeline[0].count * 100) }} toplam başvuru</small>
          </div>
        </div>
      </article>
    </section>

    <section class="lower-grid">
      <article class="panel">
        <div class="panel-heading"><div><h2>Departman performansı</h2><p>Departmanlara göre işe alım sonuçları</p></div></div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>DEPARTMAN</th><th>BAŞVURU</th><th>İŞE ALIM</th><th>DÖNÜŞÜM</th></tr></thead>
            <tbody>
              <tr v-for="department in departments" :key="department.name">
                <td><strong>{{ department.name }}</strong></td>
                <td>{{ department.applications }}</td>
                <td>{{ department.hired }}</td>
                <td><span class="rate">%{{ department.rate.toFixed(1) }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </article>

      <article class="panel">
        <div class="panel-heading"><div><h2>Pozisyonlara göre başvuru</h2><p>En çok başvuru alan pozisyonlar</p></div></div>
        <div class="position-list">
          <div v-for="position in positions" :key="position.name" class="position-item">
            <div class="position-info"><span>{{ position.name }}</span><strong>{{ position.count }}</strong></div>
            <div class="position-track"><span :style="{ width: position.percentage + '%', background: position.color }"></span></div>
          </div>
        </div>
      </article>
    </section>

    <section class="insight-grid">
      <article class="insight-card">
        <span class="insight-icon purple">◷</span>
        <div><small>Ortalama işe alım süresi</small><strong>{{ averageDays }} gün</strong><p>İlan yayınından teklif kabulüne kadar.</p></div>
      </article>
      <article class="insight-card">
        <span class="insight-icon green">↗</span>
        <div><small>En yüksek işe alım performansı</small><strong>Yazılım Geliştirme</strong><p>Seçili rapor verilerinde öne çıkan departman.</p></div>
      </article>
      <article class="insight-card">
        <span class="insight-icon orange">★</span>
        <div><small>En çok başvuru alan pozisyon</small><strong>Backend Developer</strong><p>Toplam 342 başvuru.</p></div>
      </article>
    </section>
    <p class="footnote">Not: Bu ekran portföy demosu için örnek veriler kullanır. Gerçek raporlama, backend entegrasyonu sonrasında yapılacaktır.</p>
  </main>
</template>

<style scoped>
.page{padding:8px 4px 32px;color:var(--va-text-primary)}
.page-header{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-bottom:25px}
.eyebrow{font-size:10px;letter-spacing:1.5px;font-weight:800;color:#8b83d8;margin-bottom:8px}
h1{font-size:27px;font-weight:750;margin:0 0 7px}
.subtitle,.panel-heading p{color:var(--va-text-secondary);font-size:13px;margin:0}
.header-actions{display:flex;gap:10px}
.button{border:0;border-radius:8px;padding:11px 15px;font-weight:650;font-size:12px;cursor:pointer}
.button-primary{background:#7367f0;color:white}
.period-select{border:1px solid var(--va-background-border);border-radius:8px;padding:0 12px;background:var(--va-background-element);color:var(--va-text-primary);font-size:12px}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:18px}
.stat-card,.panel,.insight-card{background:var(--va-background-element);border:1px solid var(--va-background-border);border-radius:12px}
.stat-card{padding:18px;display:flex;align-items:center;gap:13px}
.stat-icon,.insight-icon{width:40px;height:40px;border-radius:10px;display:grid;place-items:center;font-size:20px;flex:none}
.purple{background:#eeeaff;color:#7668e8}.blue{background:#e8f2ff;color:#4388dc}.orange{background:#fff1e4;color:#e99a48}.green{background:#e5f8ee;color:#31a66a}
.stat-card div{display:flex;flex-direction:column;gap:5px}
.stat-card small,.insight-card small{font-size:11px;color:var(--va-text-secondary)}
.stat-card strong{font-size:22px}
.positive{color:#26945c!important}
.main-grid,.lower-grid{display:grid;grid-template-columns:1.5fr 1fr;gap:16px;margin-bottom:16px}
.panel{padding:20px;min-width:0}
.panel-heading{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:22px}
.panel-heading h2{font-size:15px;margin:0 0 5px}
.legend{display:flex;gap:13px;font-size:10px;color:var(--va-text-secondary)}
.legend span{display:flex;align-items:center;gap:5px}
.dot{width:8px;height:8px;border-radius:50%}
.purple-dot{background:#7668e8}.green-dot{background:#36a779}
.chart{height:235px;display:flex;gap:12px}
.y-labels{display:flex;flex-direction:column;justify-content:space-between;color:var(--va-text-secondary);font-size:9px;padding-bottom:22px}
.chart-area{position:relative;flex:1;min-width:0}
.grid-lines{position:absolute;inset:0 0 22px;display:flex;flex-direction:column;justify-content:space-between}
.grid-lines span{border-top:1px dashed var(--va-background-border)}
.bar-groups{position:absolute;inset:0 0 0;display:flex;justify-content:space-around;align-items:stretch}
.bar-group{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:8px;flex:1;min-width:0}
.bars{height:calc(100% - 22px);display:flex;align-items:flex-end;gap:5px;width:70%;justify-content:center}
.bar{width:35%;min-width:5px;border-radius:4px 4px 0 0;z-index:1;transition:height .3s}
.application-bar{background:#7668e8}.hired-bar{background:#36a779}
.bar-group small{font-size:10px;color:var(--va-text-secondary)}
.funnel{display:flex;flex-direction:column;gap:13px}
.funnel-info,.position-info{display:flex;justify-content:space-between;gap:10px;font-size:11px;margin-bottom:7px}
.funnel-info strong,.position-info strong{font-size:11px}
.funnel-track,.position-track{height:8px;background:var(--va-background-secondary);border-radius:20px;overflow:hidden}
.funnel-track span,.position-track span{display:block;height:100%;border-radius:20px}
.funnel-stage>small{display:block;text-align:right;font-size:9px;color:var(--va-text-secondary);margin-top:4px}
.table-wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;text-align:left;white-space:nowrap}
th{font-size:9px;letter-spacing:.5px;color:var(--va-text-secondary);font-weight:700;padding:11px 8px;border-bottom:1px solid var(--va-background-border)}
td{font-size:11px;padding:14px 8px;border-bottom:1px solid var(--va-background-border)}
td strong{font-size:11px}
.rate{background:#e5f8ee;color:#26945c;padding:5px 8px;border-radius:20px;font-size:10px;font-weight:750}
.position-list{display:flex;flex-direction:column;gap:19px}
.position-info{margin-bottom:8px}
.insight-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.insight-card{display:flex;align-items:flex-start;gap:13px;padding:17px}
.insight-card div{display:flex;flex-direction:column;gap:5px;min-width:0}
.insight-card strong{font-size:16px}
.insight-card p{font-size:10px;color:var(--va-text-secondary);margin:0;line-height:1.5}
.footnote{font-size:10px;color:var(--va-text-secondary);margin:17px 2px}
@media(max-width:1000px){.stats{grid-template-columns:repeat(2,minmax(0,1fr))}.main-grid,.lower-grid{grid-template-columns:1fr}}
@media(max-width:650px){.page-header{align-items:flex-start;flex-direction:column}.header-actions{width:100%}.header-actions>*{flex:1;height:40px}.insight-grid{grid-template-columns:1fr}.panel{padding:14px}.legend{flex-direction:column;gap:5px}}
</style>
