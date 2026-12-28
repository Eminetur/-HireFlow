<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { api, type Candidate as ApiCandidate, type Application, type Job } from '../../services/hireflow'

const { t, locale } = useI18n()

interface CandidateView {
  id: number
  name: string
  email: string
  role: string
  experience: string
  initials: string
  color: string
  date: string
  status: string
  phone: string
  location: string
}

const candidates = ref<CandidateView[]>([])
const applications = ref<Application[]>([])
const jobs = ref<Job[]>([])
const search = ref('')
const statusFilter = ref('all')
const selectedCandidate = ref<CandidateView | null>(null)
const showAddModal = ref(false)
const loading = ref(false)
const saving = ref(false)
const errorMessage = ref('')

const newCandidate = ref({
  name: '',
  role: '',
  email: '',
  experience: '',
})

const filters = ['all', 'new', 'screening', 'interview', 'assessment', 'offer', 'hired', 'rejected', 'not_applied']

const statusLabel = (status: string) => {
  const key = status === 'Not applied' ? 'not_applied' : status
  return t(`candidates.statuses.${key}`)
}

function getInitials(name: string) {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? '')
    .join('')
}

function getStatus(candidateId: number) {
  const candidateApplications = applications.value
    .filter((application) => application.candidate_id === candidateId)
    .sort((a, b) => new Date(b.applied_at).getTime() - new Date(a.applied_at).getTime())

  return candidateApplications[0]?.status ?? 'not_applied'
}

function mapCandidate(candidate: ApiCandidate): CandidateView {
  const relatedApplications = applications.value
    .filter((application) => application.candidate_id === candidate.id)
    .sort((a, b) => new Date(b.applied_at).getTime() - new Date(a.applied_at).getTime())

  const latestApplication = relatedApplications[0]
  const relatedJob = latestApplication ? jobs.value.find((job) => job.id === latestApplication.job_id) : undefined

  const colors = ['purple', 'blue', 'pink', 'orange', 'green']
  const color = colors[candidate.id % colors.length]

  return {
    id: candidate.id,
    name: candidate.full_name,
    email: candidate.email,
    role: relatedJob?.title ?? candidate.headline ?? '—',
    experience: '—',
    initials: getInitials(candidate.full_name),
    color,
    date: new Date(candidate.created_at).toLocaleDateString(locale.value === 'tr' ? 'tr-TR' : 'en-US'),
    status: getStatus(candidate.id),
    phone: candidate.phone ?? '—',
    location: candidate.location ?? '—',
  }
}

async function loadCandidates() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [candidateData, applicationData, jobData] = await Promise.all([
      api.candidates(),
      api.applications(),
      api.jobs(),
    ])

    applications.value = applicationData
    jobs.value = jobData
    candidates.value = candidateData.map(mapCandidate)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('candidates.loadError')
  } finally {
    loading.value = false
  }
}

const filteredCandidates = computed(() => {
  return candidates.value.filter((candidate) => {
    const query = search.value.trim().toLocaleLowerCase()
    const searchableText = `${candidate.name} ${candidate.role} ${candidate.email}`.toLocaleLowerCase()

    const matchesSearch = searchableText.includes(query)
    const matchesStatus = statusFilter.value === 'all' || candidate.status === statusFilter.value

    return matchesSearch && matchesStatus
  })
})

const newCount = computed(() => candidates.value.filter((candidate) => candidate.status === 'new').length)

const screeningCount = computed(() => candidates.value.filter((candidate) => candidate.status === 'screening').length)

const hiredCount = computed(() => candidates.value.filter((candidate) => candidate.status === 'hired').length)

function statusClass(status: string) {
  const classes: Record<string, string> = {
    new: 'new',
    screening: 'degerlendiriliyor',
    interview: 'mülakat',
    assessment: 'assessment',
    offer: 'teklif',
    hired: 'hired',
    rejected: 'olumsuz',
    not_applied: 'not-applied',
  }

  return classes[status] ?? 'new'
}

function clearFilters() {
  search.value = ''
  statusFilter.value = 'all'
}

function openAddModal() {
  errorMessage.value = ''
  showAddModal.value = true
}

async function addCandidate() {
  if (!newCandidate.value.name.trim() || !newCandidate.value.email.trim()) {
    return
  }

  saving.value = true
  errorMessage.value = ''

  try {
    await api.createCandidate({
      full_name: newCandidate.value.name.trim(),
      email: newCandidate.value.email.trim(),
      headline: newCandidate.value.role.trim() || undefined,
    })

    newCandidate.value = {
      name: '',
      role: '',
      email: '',
      experience: '',
    }

    showAddModal.value = false
    await loadCandidates()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('candidates.createError')
  } finally {
    saving.value = false
  }
}

onMounted(loadCandidates)
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">{{ t('candidates.eyebrow') }}</div>
        <h1>{{ t('candidates.title') }}</h1>
        <p class="subtitle">{{ t('candidates.subtitle') }}</p>
      </div>
      <div class="header-actions">
        <button class="button button-primary" @click="openAddModal">＋ {{ t('candidates.add') }}</button>
      </div>
    </header>

    <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">♙</span>
        <div>
          <small>{{ t('candidates.total') }}</small>
          <strong>{{ candidates.length.toLocaleString(locale === 'tr' ? 'tr-TR' : 'en-US') }}</strong>
          <small class="positive">↑ %12,8 {{ locale === 'tr' ? 'geçen aya göre' : 'vs. last month' }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">◷</span>
        <div>
          <small>{{ t('candidates.new') }}</small>
          <strong>{{ newCount }}</strong>
          <small class="muted">{{ t('candidates.last30') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◎</span>
        <div>
          <small>{{ t('candidates.screening') }}</small>
          <strong>{{ screeningCount }}</strong>
          <small class="muted">{{ t('candidates.pending') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div>
          <small>{{ t('candidates.hired') }}</small>
          <strong>{{ hiredCount }}</strong>
          <small class="positive">{{ t('candidates.thisMonth') }}</small>
        </div>
      </article>
    </section>

    <section class="panel">
      <div class="panel-heading">
        <div>
          <h2>{{ t('candidates.pool') }}</h2>
          <p>
            {{ filteredCandidates.length }}
            {{ t('candidates.listed') }}
          </p>
        </div>
        <button class="button button-light" @click="clearFilters">
          {{ t('candidates.clear') }}
        </button>
      </div>

      <div class="toolbar">
        <div class="search-box">
          <span>⌕</span>
          <input v-model="search" :placeholder="t('candidates.search')" />
        </div>
        <select v-model="statusFilter" class="filter-select">
          <option v-for="filter in filters" :key="filter" :value="filter">
            {{ filter === 'all' ? t('candidates.all') : statusLabel(filter) }}
          </option>
        </select>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>{{ t('candidates.candidate') }}</th>
              <th>{{ t('candidates.position') }}</th>
              <th>{{ t('candidates.experience') }}</th>
              <th>{{ t('candidates.applicationDate') }}</th>
              <th>{{ t('candidates.status') }}</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="candidate in filteredCandidates" :key="candidate.id" @click="selectedCandidate = candidate">
              <td>
                <div class="person">
                  <span class="avatar" :class="candidate.color">
                    {{ candidate.initials }}
                  </span>
                  <div>
                    <strong>{{ candidate.name }}</strong>
                    <small>{{ candidate.email }}</small>
                  </div>
                </div>
              </td>
              <td>{{ candidate.role }}</td>
              <td>{{ candidate.experience }}</td>
              <td>{{ candidate.date }}</td>
              <td>
                <span class="status" :class="statusClass(candidate.status)">
                  {{ statusLabel(candidate.status) }}
                </span>
              </td>
              <td>
                <button class="more" :aria-label="t('candidates.details')" @click.stop="selectedCandidate = candidate">
                  •••
                </button>
              </td>
            </tr>
            <tr v-if="loading">
              <td colspan="6" class="empty">{{ t('candidates.loading') }}</td>
            </tr>
            <tr v-else-if="filteredCandidates.length === 0">
              <td colspan="6" class="empty">{{ t('candidates.empty') }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <div v-if="showAddModal" class="modal-backdrop candidate-backdrop" @click.self="showAddModal = false">
      <form class="modal candidate-modal" @submit.prevent="addCandidate">
        <button type="button" class="modal-close" :aria-label="t('candidates.close')" @click="showAddModal = false">
          ×
        </button>

        <div class="candidate-modal-heading">
          <div class="candidate-modal-icon">＋</div>
          <div>
            <div class="eyebrow">{{ t('candidates.management') }}</div>
            <h2>{{ t('candidates.newCandidate') }}</h2>
            <p>{{ t('candidates.modalDescription') }}</p>
          </div>
        </div>

        <div class="candidate-form-section">
          <h3>{{ t('candidates.personalInfo') }}</h3>
          <div class="candidate-form-grid">
            <label class="candidate-field candidate-field-full">
              <span>{{ t('candidates.fullName') }} <b>*</b></span>
              <input
                v-model.trim="newCandidate.name"
                required
                :placeholder="t('candidates.namePlaceholder')"
                autocomplete="name"
              />
            </label>

            <label class="candidate-field candidate-field-full">
              <span>{{ t('candidates.email') }} <b>*</b></span>
              <input
                v-model.trim="newCandidate.email"
                required
                type="email"
                placeholder="name@example.com"
                autocomplete="email"
              />
            </label>

            <label class="candidate-field">
              <span>{{ t('candidates.appliedPosition') }}</span>
              <select v-model="newCandidate.role">
                <option value="">{{ t('candidates.all') }}</option>
                <option value="Backend Developer">{{ t('candidates.positions.backend') }}</option>
                <option value="Frontend Developer">{{ t('candidates.positions.frontend') }}</option>
                <option value="Senior Frontend Developer">{{ t('candidates.positions.seniorFrontend') }}</option>
                <option value="UI/UX Designer">{{ t('candidates.positions.designer') }}</option>
                <option value="Product Manager">{{ t('candidates.positions.product') }}</option>
                <option value="Data Analyst">{{ t('candidates.positions.data') }}</option>
                <option value="DevOps Engineer">{{ t('candidates.positions.devops') }}</option>
              </select>
            </label>

            <label class="candidate-field">
              <span>{{ t('candidates.experienceDuration') }}</span>
              <input v-model.trim="newCandidate.experience" :placeholder="t('candidates.experiencePlaceholder')" />
            </label>
          </div>
        </div>

        <div class="candidate-form-note">
          <span>ⓘ</span>
          <p>{{ t('candidates.note') }}</p>
        </div>

        <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>

        <div class="candidate-modal-actions">
          <button type="button" class="button button-light" @click="showAddModal = false">
            {{ t('candidates.cancel') }}
          </button>
          <button type="submit" class="button button-primary" :disabled="saving">
            {{ saving ? t('candidates.loading') : t('candidates.save') }}
            <span>→</span>
          </button>
        </div>
      </form>
    </div>

    <div v-if="selectedCandidate" class="modal-backdrop" @click.self="selectedCandidate = null">
      <section class="modal">
        <button class="modal-close" :aria-label="t('candidates.close')" @click="selectedCandidate = null">×</button>
        <div class="eyebrow">{{ t('candidates.detail') }}</div>
        <h2>{{ selectedCandidate.name }}</h2>
        <p class="subtitle">{{ selectedCandidate.role }}</p>

        <div class="detail-row">
          <span>{{ t('candidates.email') }}</span>
          <strong>{{ selectedCandidate.email }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('candidates.experience') }}</span>
          <strong>{{ selectedCandidate.experience }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('candidates.date') }}</span>
          <strong>{{ selectedCandidate.date }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('candidates.status') }}</span>
          <strong>{{ statusLabel(selectedCandidate.status) }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ locale === 'tr' ? 'Telefon' : 'Phone' }}</span>
          <strong>{{ selectedCandidate.phone }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ locale === 'tr' ? 'Konum' : 'Location' }}</span>
          <strong>{{ selectedCandidate.location }}</strong>
        </div>

        <button class="button button-primary full" @click="selectedCandidate = null">
          {{ t('candidates.close') }}
        </button>
      </section>
    </div>
  </main>
</template>

''' path.write_text(new_content + content[style_start:], encoding="utf-8") print("CandidatesPage.vue güncellendi. Mevcut
style scoped bölümü korundu.") PYs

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
  font-size: 22px;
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
  font-size: 10px;
  letter-spacing: 0.6px;
  color: var(--va-text-secondary);
  font-weight: 700;
  padding: 12px 10px;
  border-bottom: 1px solid var(--va-background-border);
}
td {
  font-size: 12px;
  padding: 14px 10px;
  border-bottom: 1px solid var(--va-background-border);
}
tbody tr {
  cursor: pointer;
}
tbody tr:hover {
  background: var(--va-background-secondary);
}
.person {
  display: flex;
  align-items: center;
  gap: 10px;
}
.person > div {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.person strong {
  font-size: 12px;
}
.person small {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  font-size: 11px;
  font-weight: 750;
}
.avatar.purple {
  background: #eeeaff;
  color: #7668e8;
}
.avatar.blue {
  background: #e8f2ff;
  color: #4388dc;
}
.avatar.pink {
  background: #ffeaf2;
  color: #d45d91;
}
.avatar.orange {
  background: #fff1e4;
  color: #d78a3d;
}
.avatar.green {
  background: #e5f8ee;
  color: #31a66a;
}
.status {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 20px;
  font-size: 10px;
  font-weight: 700;
  background: #eeeaff;
  color: #7668e8;
}
.status.degerlendiriliyor,
.status.mülakat {
  background: #e8f2ff;
  color: #4388dc;
}
.status.teklif {
  background: #e5f8ee;
  color: #26945c;
}
.status.olumsuz {
  background: #ffe9e9;
  color: #d45c5c;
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
  width: min(440px, 100%);
  box-shadow: 0 20px 60px #0003;
}
.modal h2 {
  margin: 0 0 5px;
  font-size: 22px;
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
.detail-row {
  display: flex;
  justify-content: space-between;
  gap: 15px;
  padding: 14px 0;
  border-bottom: 1px solid var(--va-background-border);
  font-size: 12px;
}
.detail-row span {
  color: var(--va-text-secondary);
}
.full {
  width: 100%;
  margin-top: 20px;
}
@media (max-width: 900px) {
  .stats {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (max-width: 600px) {
  .page-header {
    align-items: flex-start;
    flex-direction: column;
  }
  .stats {
    grid-template-columns: 1fr 1fr;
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
}

/* Aday ekleme formu */
.candidate-backdrop {
  overflow-y: auto;
  padding: 28px 16px;
}

.candidate-modal {
  width: min(680px, 100%);
  max-height: calc(100vh - 56px);
  overflow-y: auto;
  padding: 32px;
  border: 1px solid var(--va-background-border);
  border-radius: 18px;
}

.candidate-modal-heading {
  display: flex;
  align-items: center;
  gap: 16px;
  padding-right: 28px;
  margin-bottom: 28px;
}

.candidate-modal-icon {
  width: 50px;
  height: 50px;
  flex: 0 0 50px;
  display: grid;
  place-items: center;
  border-radius: 14px;
  background: #eeeaff;
  color: #7668e8;
  font-size: 27px;
}

.candidate-modal-heading .eyebrow {
  margin-bottom: 6px;
}

.candidate-modal-heading h2 {
  margin: 0 0 6px;
  color: var(--va-text-primary);
  font-size: 23px;
  font-weight: 750;
}

.candidate-modal-heading p {
  margin: 0;
  color: var(--va-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.candidate-form-section {
  padding: 22px;
  border: 1px solid var(--va-background-border);
  border-radius: 12px;
  background: var(--va-background-secondary);
}

.candidate-form-section h3 {
  margin: 0 0 20px;
  color: var(--va-text-primary);
  font-size: 14px;
  font-weight: 700;
}

.candidate-form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px 16px;
}

.candidate-field {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 8px;
  min-width: 0;
  margin: 0;
  color: var(--va-text-primary);
  font-size: 12px;
  font-weight: 650;
}

.candidate-field-full {
  grid-column: 1 / -1;
}

.candidate-field span b {
  color: #dc5555;
}

.candidate-field input,
.candidate-field select {
  display: block;
  box-sizing: border-box;
  width: 100%;
  min-width: 0;
  height: 44px;
  margin: 0;
  padding: 0 13px;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  outline: none;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font-family: inherit;
  font-size: 13px;
  font-weight: 400;
  transition:
    border-color 0.2s,
    box-shadow 0.2s;
}

.candidate-field input::placeholder {
  color: var(--va-text-secondary);
  opacity: 0.75;
}

.candidate-field input:focus,
.candidate-field select:focus {
  border-color: #7668e8;
  box-shadow: 0 0 0 3px #7668e81c;
}

.candidate-form-note {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-top: 18px;
  padding: 12px 14px;
  border-radius: 9px;
  background: #eeeaff80;
  color: #7164ce;
}

.candidate-form-note span {
  font-size: 16px;
}

.candidate-form-note p {
  margin: 1px 0 0;
  font-size: 11px;
  line-height: 1.6;
}

.candidate-modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--va-background-border);
}

.candidate-modal-actions .button {
  min-width: 112px;
  min-height: 42px;
}

.candidate-modal-actions .button-primary span {
  margin-left: 8px;
  font-size: 16px;
}

@media (max-width: 600px) {
  .candidate-backdrop {
    padding: 12px;
    align-items: start;
  }

  .candidate-modal {
    max-height: calc(100vh - 24px);
    padding: 22px 17px;
    border-radius: 14px;
  }

  .candidate-modal-heading {
    gap: 12px;
    margin-bottom: 20px;
  }

  .candidate-modal-heading h2 {
    font-size: 20px;
  }

  .candidate-form-section {
    padding: 16px;
  }

  .candidate-form-grid {
    grid-template-columns: 1fr;
    gap: 15px;
  }

  .candidate-field-full {
    grid-column: auto;
  }

  .candidate-modal-actions {
    flex-direction: column-reverse;
  }

  .candidate-modal-actions .button {
    width: 100%;
  }
}
</style>
