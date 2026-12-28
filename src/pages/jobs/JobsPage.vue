<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { api, type Job, type Department, type Application } from '../../services/hireflow'

const { t, locale } = useI18n()

const records = ref<Job[]>([])
const departments = ref<Department[]>([])
const applications = ref<Application[]>([])
const loading = ref(false)
const error = ref('')
const search = ref('')
const statusFilter = ref('all')
const showModal = ref(false)

const form = ref({
  title: '',
  department: 'Software',
  location: 'Remote',
  type: 'full_time',
})

const jobs = computed(() =>
  records.value.map((job) => ({
    ...job,
    department: departments.value.find((item) => item.id === job.department_id)?.name ?? 'Unassigned',
    location: job.location || 'Not specified',
    type: t(`jobs.types.${job.employment_type}`),
    status: t(`jobs.statuses.${job.status}`),
    statusCode: job.status,
    date: new Date(job.created_at).toLocaleDateString(locale.value === 'tr' ? 'tr-TR' : 'en-US'),
    applications: applications.value.filter((item) => item.job_id === job.id).length,
  })),
)

const filteredJobs = computed(() =>
  jobs.value.filter((job) => {
    const query = search.value.trim().toLowerCase()
    const matchesSearch = `${job.title} ${job.department} ${job.location}`.toLowerCase().includes(query)
    const matchesStatus = statusFilter.value === 'all' || job.statusCode === statusFilter.value

    return matchesSearch && matchesStatus
  }),
)

const publishedCount = computed(() => records.value.filter((job) => job.status === 'published').length)
const draftCount = computed(() => records.value.filter((job) => job.status === 'draft').length)
const totalApplications = computed(() => jobs.value.reduce((sum, job) => sum + job.applications, 0))

async function loadData() {
  loading.value = true
  error.value = ''

  try {
    const [jobData, departmentData, applicationData] = await Promise.all([
      api.jobs(),
      api.departments(),
      api.applications(),
    ])

    records.value = jobData
    departments.value = departmentData
    applications.value = applicationData
  } catch (err) {
    console.error('Job listings could not be loaded:', err)
    error.value = err instanceof Error ? err.message : t('jobs.loadError')
  } finally {
    loading.value = false
  }
}

function clearFilters() {
  search.value = ''
  statusFilter.value = 'all'
}

function resetForm() {
  form.value = {
    title: '',
    department: 'Software',
    location: 'Remote',
    type: 'full_time',
  }
}

async function createJob() {
  const title = form.value.title.trim()
  if (!title) return

  const department = departments.value.find((item) => item.name.toLowerCase() === form.value.department.toLowerCase())

  try {
    error.value = ''

    const created = await api.createJob({
      title,
      description: `${title} position description`,
      department_id: department?.id ?? null,
      location: form.value.location,
      employment_type: form.value.type,
      status: 'draft',
    })

    records.value.unshift(created)
    resetForm()
    showModal.value = false
  } catch (err) {
    console.error('Job posting could not be created:', err)
    error.value = err instanceof Error ? err.message : t('jobs.createError')
  }
}

async function toggleJobStatus(job: (typeof jobs.value)[number]) {
  const record = records.value.find((item) => item.id === job.id)
  if (!record) return

  const nextStatus = record.status === 'published' ? 'closed' : 'published'

  try {
    error.value = ''
    const updated = await api.updateJob(record.id, { status: nextStatus })
    records.value = records.value.map((item) => (item.id === updated.id ? updated : item))
  } catch (err) {
    console.error('Job status could not be updated:', err)
    error.value = err instanceof Error ? err.message : t('jobs.updateError')
  }
}

function statusClass(status: string) {
  if (status === 'published') return 'live'
  if (status === 'draft') return 'draft'
  return 'closed'
}

onMounted(loadData)
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">RECRUITMENT MANAGEMENT</div>
        <h1>{{ t('jobs.title') }}</h1>
        <p class="subtitle">{{ t('jobs.description') }}</p>
      </div>
      <button class="button button-primary" @click="showModal = true">＋ {{ t('jobs.create') }}</button>
    </header>

    <p v-if="error" class="empty">{{ error }}</p>
    <p v-if="loading" class="empty">{{ t('jobs.loading') }}</p>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">▤</span>
        <div>
          <small>{{ t('jobs.total') }}</small>
          <strong>{{ jobs.length }}</strong>
          <small class="muted">{{ t('jobs.allPositions') }}</small>
        </div>
      </article>

      <article class="stat-card">
        <span class="stat-icon green">●</span>
        <div>
          <small>{{ t('jobs.published') }}</small>
          <strong>{{ publishedCount }}</strong>
          <small class="positive">{{ t('jobs.active') }}</small>
        </div>
      </article>

      <article class="stat-card">
        <span class="stat-icon orange">◷</span>
        <div>
          <small>{{ t('jobs.drafts') }}</small>
          <strong>{{ draftCount }}</strong>
          <small class="muted">{{ t('jobs.waiting') }}</small>
        </div>
      </article>

      <article class="stat-card">
        <span class="stat-icon blue">♙</span>
        <div>
          <small>{{ t('jobs.applications') }}</small>
          <strong>{{ totalApplications }}</strong>
          <small class="muted">{{ t('jobs.allJobs') }}</small>
        </div>
      </article>
    </section>

    <section class="panel">
      <div class="panel-heading">
        <div>
          <h2>{{ t('jobs.positions') }}</h2>
          <p>{{ filteredJobs.length }} {{ t('jobs.listed') }}</p>
        </div>
        <button class="button button-light" @click="clearFilters">
          {{ t('jobs.clearFilters') }}
        </button>
      </div>

      <div class="toolbar">
        <div class="search-box">
          <span>⌕</span>
          <input v-model="search" :placeholder="t('jobs.search')" />
        </div>

        <select v-model="statusFilter" class="filter-select">
          <option value="all">{{ t('jobs.all') }}</option>
          <option value="published">{{ t('jobs.statuses.published') }}</option>
          <option value="draft">{{ t('jobs.statuses.draft') }}</option>
          <option value="closed">{{ t('jobs.statuses.closed') }}</option>
          <option value="paused">{{ t('jobs.statuses.paused') }}</option>
        </select>
      </div>

      <div class="job-list">
        <article v-for="job in filteredJobs" :key="job.id" class="job-row">
          <div class="job-symbol">▤</div>

          <div class="job-main">
            <strong>{{ job.title }}</strong>
            <span>{{ job.department }} <i>•</i> {{ job.location }}</span>
          </div>

          <div class="job-meta">
            <strong>{{ job.applications }}</strong>
            <span>{{ t('jobs.application') }}</span>
          </div>

          <div class="job-meta">
            <strong>{{ job.type }}</strong>
            <span>{{ t('jobs.employmentType') }}</span>
          </div>

          <div class="job-status">
            <span class="status" :class="statusClass(job.statusCode)">
              {{ job.status }}
            </span>
            <small>{{ job.date }}</small>
          </div>

          <button class="more" :aria-label="job.title + ' change status'" @click="toggleJobStatus(job)">•••</button>
        </article>

        <div v-if="filteredJobs.length === 0" class="empty">
          {{ t('jobs.noResults') }}
        </div>
      </div>
    </section>

    <div v-if="showModal" class="modal-backdrop" @click.self="showModal = false">
      <form class="modal" @submit.prevent="createJob">
        <button type="button" class="modal-close" @click="showModal = false">×</button>

        <div class="eyebrow">{{ t('jobs.newPosition') }}</div>
        <h2>{{ t('jobs.createTitle') }}</h2>
        <p class="subtitle">{{ t('jobs.createDescription') }}</p>

        <label>
          {{ t('jobs.jobTitle') }}
          <input v-model="form.title" required :placeholder="t('jobs.titlePlaceholder')" />
        </label>

        <label>
          {{ t('jobs.department') }}
          <select v-model="form.department">
            <option>Software</option>
            <option>Design</option>
            <option>Product</option>
            <option>Data</option>
            <option>Human Resources</option>
            <option>Infrastructure</option>
          </select>
        </label>

        <label>
          {{ t('jobs.location') }}
          <select v-model="form.location">
            <option value="Istanbul / Hybrid">{{ t('jobs.locations.istanbulHybrid') }}</option>
            <option value="Istanbul / On-site">{{ t('jobs.locations.istanbulOnsite') }}</option>
            <option value="Remote">{{ t('jobs.locations.remoteOption') }}</option>
            <option value="Ankara / Hybrid">{{ t('jobs.locations.ankaraHybrid') }}</option>
          </select>
        </label>

        <label>
          {{ t('jobs.type') }}
          <select v-model="form.type">
            <option value="full_time">{{ t('jobs.types.full_time') }}</option>
            <option value="part_time">{{ t('jobs.types.part_time') }}</option>
            <option value="internship">{{ t('jobs.types.internship') }}</option>
            <option value="contract">{{ t('jobs.types.contract') }}</option>
          </select>
        </label>

        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showModal = false">
            {{ t('jobs.cancel') }}
          </button>
          <button type="submit" class="button button-primary">
            {{ t('jobs.createDraft') }}
          </button>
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
