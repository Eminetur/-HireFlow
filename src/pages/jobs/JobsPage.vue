<script setup lang="ts">
import { computed, ref } from 'vue'
import { useHireFlowStore } from '../../stores/hireflow'

const store = useHireFlowStore()
const jobs = computed(() => store.jobs)
const search = ref('')
const statusFilter = ref('Tümü')
const showModal = ref(false)
const form = ref({ title: '', department: 'Yazılım', location: 'İstanbul / Hibrit', type: 'Tam zamanlı' })

const filteredJobs = computed(() =>
  jobs.value.filter((job) => {
    const matchesSearch = `${job.title} ${job.department} ${job.location}`
      .toLocaleLowerCase('tr')
      .includes(search.value.toLocaleLowerCase('tr'))
    return matchesSearch && (statusFilter.value === 'Tümü' || job.status === statusFilter.value)
  }),
)

function createJob() {
  if (!form.value.title.trim()) return
  store.addJob({ ...form.value, title: form.value.title.trim() })
  form.value = { title: '', department: 'Yazılım', location: 'İstanbul / Hibrit', type: 'Tam zamanlı' }
  showModal.value = false
}

function statusClass(status: string) {
  return status === 'Yayında' ? 'live' : status === 'Taslak' ? 'draft' : 'closed'
}
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">İŞE ALIM YÖNETİMİ</div>
        <h1>İş İlanları</h1>
        <p class="subtitle">Açık pozisyonlarınızı yönetin ve başvuruları takip edin.</p>
      </div>
      <button class="button button-primary" @click="showModal = true">＋ Yeni ilan oluştur</button>
    </header>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">▤</span>
        <div>
          <small>Toplam ilan</small><strong>{{ jobs.length }}</strong
          ><small class="muted">Tüm pozisyonlar</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">●</span>
        <div>
          <small>Yayındaki ilanlar</small><strong>{{ jobs.filter((j) => j.status === 'Yayında').length }}</strong
          ><small class="positive">Aktif başvurular</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◷</span>
        <div>
          <small>Taslak ilanlar</small><strong>{{ jobs.filter((j) => j.status === 'Taslak').length }}</strong
          ><small class="muted">Yayınlanmayı bekliyor</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">♙</span>
        <div>
          <small>Toplam başvuru</small><strong>{{ jobs.reduce((sum, job) => sum + job.applications, 0) }}</strong
          ><small class="muted">Tüm ilanlar</small>
        </div>
      </article>
    </section>

    <section class="panel">
      <div class="panel-heading">
        <div>
          <h2>Pozisyonlar</h2>
          <p>{{ filteredJobs.length }} ilan listeleniyor</p>
        </div>
        <button
          class="button button-light"
          @click="search = ''; statusFilter = 'Tümü'"
        >
          Filtreleri temizle
        </button>
      </div>
      <div class="toolbar">
        <div class="search-box">
          <span>⌕</span><input v-model="search" placeholder="Pozisyon, departman veya konum ara..." />
        </div>
        <select v-model="statusFilter" class="filter-select">
          <option>Tümü</option>
          <option>Yayında</option>
          <option>Taslak</option>
          <option>Kapalı</option>
        </select>
      </div>
      <div class="job-list">
        <article v-for="job in filteredJobs" :key="job.id" class="job-row">
          <div class="job-symbol">▤</div>
          <div class="job-main">
            <strong>{{ job.title }}</strong
            ><span>{{ job.department }} <i>•</i> {{ job.location }}</span>
          </div>
          <div class="job-meta">
            <strong>{{ job.applications }}</strong
            ><span>Başvuru</span>
          </div>
          <div class="job-meta">
            <strong>{{ job.type }}</strong
            ><span>Çalışma şekli</span>
          </div>
          <div class="job-status">
            <span class="status" :class="statusClass(job.status)">{{ job.status }}</span
            ><small>{{ job.date }}</small>
          </div>
          <button
            class="more"
            :aria-label="job.title + ' ilanını kapat'"
            @click="job.status = job.status === 'Yayında' ? 'Kapalı' : 'Yayında'"
          >
            •••
          </button>
        </article>
        <div v-if="filteredJobs.length === 0" class="empty">Aramanızla eşleşen ilan bulunamadı.</div>
      </div>
    </section>

    <div v-if="showModal" class="modal-backdrop" @click.self="showModal = false">
      <form class="modal" @submit.prevent="createJob">
        <button type="button" class="modal-close" @click="showModal = false">×</button>
        <div class="eyebrow">YENİ POZİSYON</div>
        <h2>İş ilanı oluştur</h2>
        <p class="subtitle">İlan bilgilerini girerek taslak oluşturun.</p>
        <label>Pozisyon adı<input v-model="form.title" required placeholder="Örn. Backend Developer" /></label>
        <label
          >Departman<select v-model="form.department">
            <option>Yazılım</option>
            <option>Tasarım</option>
            <option>Ürün</option>
            <option>Veri</option>
            <option>İnsan Kaynakları</option>
            <option>Altyapı</option>
          </select></label
        >
        <label
          >Konum<select v-model="form.location">
            <option>İstanbul / Hibrit</option>
            <option>İstanbul / Ofis</option>
            <option>Uzaktan</option>
            <option>Ankara / Hibrit</option>
          </select></label
        >
        <label
          >Çalışma şekli<select v-model="form.type">
            <option>Tam zamanlı</option>
            <option>Yarı zamanlı</option>
            <option>Staj</option>
            <option>Sözleşmeli</option>
          </select></label
        >
        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showModal = false">Vazgeç</button
          ><button type="submit" class="button button-primary">Taslak oluştur</button>
        </div>
      </form>
    </div>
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
  margin-bottom: 26px;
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
.button {
  border: 0;
  border-radius: 8px;
  padding: 11px 16px;
  font-weight: 650;
  font-size: 12px;
  cursor: pointer;
}
.button-primary {
  background: #7367f0;
  color: white;
}
.button-light {
  background: var(--va-background-element);
  color: var(--va-text-primary);
}
.stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 22px;
}
.stat-card,
.panel {
  background: var(--va-background-element);
  border: 1px solid var(--va-background-border);
  border-radius: 12px;
}
.stat-card {
  padding: 19px;
  display: flex;
  align-items: center;
  gap: 14px;
}
.stat-icon {
  width: 42px;
  height: 42px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  font-size: 21px;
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
.stat-card small {
  font-size: 11px;
  color: var(--va-text-secondary);
}
.stat-card strong {
  font-size: 23px;
}
.positive {
  color: #25a66a !important;
}
.muted {
  color: var(--va-text-secondary);
}
.panel {
  padding: 22px;
}
.panel-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.panel-heading h2 {
  font-size: 16px;
  margin: 0 0 5px;
}
.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 18px;
}
.search-box {
  display: flex;
  align-items: center;
  gap: 9px;
  flex: 1;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 12px;
  color: var(--va-text-secondary);
}
.search-box input {
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--va-text-primary);
  width: 100%;
  height: 40px;
  font: inherit;
  font-size: 12px;
}
.filter-select {
  min-width: 180px;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 12px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
}
.job-row {
  display: grid;
  grid-template-columns: 42px minmax(180px, 1fr) 90px 130px 110px 25px;
  align-items: center;
  gap: 14px;
  padding: 17px 8px;
  border-bottom: 1px solid var(--va-background-border);
}
.job-row:hover {
  background: var(--va-background-secondary);
}
.job-symbol {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: #eeeaff;
  color: #7668e8;
  display: grid;
  place-items: center;
  font-size: 18px;
}
.job-main,
.job-meta,
.job-status {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.job-main strong {
  font-size: 13px;
}
.job-main span,
.job-meta span,
.job-status small {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.job-main i {
  font-style: normal;
  margin: 0 4px;
}
.job-meta strong {
  font-size: 13px;
}
.status {
  display: inline-block;
  width: max-content;
  padding: 5px 9px;
  border-radius: 20px;
  font-size: 10px;
  font-weight: 700;
}
.live {
  background: #e5f8ee;
  color: #26945c;
}
.draft {
  background: #fff1e4;
  color: #d78a3d;
}
.closed {
  background: #f0f0f0;
  color: #777;
}
.more {
  border: 0;
  background: transparent;
  color: var(--va-text-secondary);
  cursor: pointer;
}
.empty {
  text-align: center;
  padding: 30px;
  color: var(--va-text-secondary);
}
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: #10182880;
  display: grid;
  place-items: center;
  z-index: 1000;
  padding: 20px;
}
.modal {
  position: relative;
  background: var(--va-background-element);
  border-radius: 14px;
  padding: 28px;
  width: min(480px, 100%);
  max-height: 90vh;
  overflow: auto;
  box-shadow: 0 20px 60px #0003;
}
.modal h2 {
  font-size: 21px;
  margin: 0 0 7px;
}
.modal-close {
  position: absolute;
  right: 18px;
  top: 14px;
  border: 0;
  background: transparent;
  font-size: 25px;
  cursor: pointer;
  color: var(--va-text-secondary);
}
.modal label {
  display: flex;
  flex-direction: column;
  gap: 7px;
  font-size: 12px;
  font-weight: 650;
  margin-top: 17px;
}
.modal input,
.modal select {
  height: 40px;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 11px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font: inherit;
  font-weight: 400;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 24px;
}
@media (max-width: 900px) {
  .stats {
    grid-template-columns: repeat(2, 1fr);
  }
  .job-row {
    grid-template-columns: 38px minmax(160px, 1fr) 70px 100px 90px 20px;
    gap: 8px;
  }
}
@media (max-width: 650px) {
  .page-header {
    align-items: flex-start;
    flex-direction: column;
  }
  .toolbar {
    flex-direction: column;
  }
  .filter-select {
    height: 40px;
  }
  .panel {
    padding: 14px;
  }
  .job-row {
    grid-template-columns: 38px 1fr 65px 20px;
  }
  .job-meta:nth-of-type(2),
  .job-status small {
    display: none;
  }
  .job-status {
    grid-column: 2;
  }
  .job-row .more {
    grid-column: 4;
    grid-row: 1;
  }
}
</style>
