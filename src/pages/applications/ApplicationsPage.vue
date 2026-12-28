<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { api } from '../../services/hireflow'

const { t, locale } = useI18n()

type Stage = 'Yeni' | 'İncelemede' | 'Mülakat' | 'Değerlendirme' | 'Teklif' | 'İşe Alındı' | 'Reddedildi'
type ApplicationStatus = 'new' | 'screening' | 'interview' | 'assessment' | 'offer' | 'hired' | 'rejected'

interface ApplicationCard {
  id: number
  candidateId: number
  jobId: number
  name: string
  email: string
  position: string
  initials: string
  color: string
  date: string
  score: number | null
  stage: Stage
  source: string | null
}

const stages: Stage[] = ['Yeni', 'İncelemede', 'Mülakat', 'Değerlendirme', 'Teklif', 'İşe Alındı', 'Reddedildi']

const statusToStage: Record<ApplicationStatus, Stage> = {
  new: 'Yeni',
  screening: 'İncelemede',
  interview: 'Mülakat',
  assessment: 'Değerlendirme',
  offer: 'Teklif',
  hired: 'İşe Alındı',
  rejected: 'Reddedildi',
}

const stageToStatus: Record<Stage, ApplicationStatus> = {
  Yeni: 'new',
  İncelemede: 'screening',
  Mülakat: 'interview',
  Değerlendirme: 'assessment',
  Teklif: 'offer',
  'İşe Alındı': 'hired',
  Reddedildi: 'rejected',
}

const stageLabel = (stage: Stage) => {
  const keys: Record<Stage, string> = {
    Yeni: 'stages.new',
    İncelemede: 'stages.screening',
    Mülakat: 'stages.interview',
    Değerlendirme: 'stages.assessment',
    Teklif: 'stages.offer',
    'İşe Alındı': 'stages.hired',
    Reddedildi: 'stages.rejected',
  }
  return t(`applicationsPage.${keys[stage]}`)
}

const applications = ref<ApplicationCard[]>([])
const candidates = ref<Awaited<ReturnType<typeof api.candidates>>>([])
const jobs = ref<Awaited<ReturnType<typeof api.jobs>>>([])

const loading = ref(false)
const saving = ref(false)
const errorMessage = ref('')
const search = ref('')
const draggedId = ref<number | null>(null)
const selected = ref<ApplicationCard | null>(null)
const showModal = ref(false)

const newApplication = ref({
  candidateId: null as number | null,
  jobId: null as number | null,
})

const selectedCandidate = computed(
  () => candidates.value.find((candidate) => candidate.id === newApplication.value.candidateId) ?? null,
)

const publishedJobs = computed(() => jobs.value.filter((job) => job.status === 'published'))

const filteredApplications = computed(() => {
  const language = locale.value === 'tr' ? 'tr-TR' : 'en-GB'
  const query = search.value.toLocaleLowerCase(language)

  return applications.value.filter((item) =>
    `${item.name} ${item.position} ${item.email}`.toLocaleLowerCase(language).includes(query),
  )
})

const reviewCount = computed(
  () => applications.value.filter((item) => ['Yeni', 'İncelemede'].includes(item.stage)).length,
)

const interviewCount = computed(
  () => applications.value.filter((item) => ['Mülakat', 'Değerlendirme'].includes(item.stage)).length,
)

const hiredCount = computed(() => applications.value.filter((item) => item.stage === 'İşe Alındı').length)

function stageItems(stage: Stage) {
  return filteredApplications.value.filter((item) => item.stage === stage)
}

function initialsOf(name: string) {
  const language = locale.value === 'tr' ? 'tr-TR' : 'en-GB'
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part.charAt(0).toLocaleUpperCase(language))
    .join('')
}

function colorOf(id: number) {
  return ['purple', 'blue', 'pink', 'orange', 'green'][id % 5]
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat(locale.value === 'tr' ? 'tr-TR' : 'en-GB', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  }).format(new Date(value))
}

function mapApplication(application: Awaited<ReturnType<typeof api.applications>>[number]): ApplicationCard {
  const candidate = candidates.value.find((item) => item.id === application.candidate_id)
  const job = jobs.value.find((item) => item.id === application.job_id)
  const fullName = candidate?.full_name ?? `${t('applicationsPage.candidateFallback')} #${application.candidate_id}`

  return {
    id: application.id,
    candidateId: application.candidate_id,
    jobId: application.job_id,
    name: fullName,
    email: candidate?.email ?? t('applicationsPage.noEmail'),
    position: job?.title ?? `${t('applicationsPage.jobFallback')} #${application.job_id}`,
    initials: initialsOf(fullName),
    color: colorOf(application.candidate_id),
    date: formatDate(application.applied_at),
    score: null,
    stage: statusToStage[application.status as ApplicationStatus] ?? 'Yeni',
    source: application.source,
  }
}

async function loadData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [candidateData, jobData, applicationData] = await Promise.all([
      api.candidates(),
      api.jobs(),
      api.applications(),
    ])

    candidates.value = candidateData
    jobs.value = jobData
    applications.value = applicationData.map(mapApplication)

    if (selected.value) {
      selected.value = applications.value.find((item) => item.id === selected.value?.id) ?? null
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('applicationsPage.loadError')
  } finally {
    loading.value = false
  }
}

async function moveApplication(id: number, stage: Stage) {
  const item = applications.value.find((application) => application.id === id)
  if (!item || !stageToStatus[stage]) return

  const newStatus = stageToStatus[stage]
  const oldStage = item.stage

  if (oldStage === stage) return

  errorMessage.value = ''

  try {
    await api.updateApplicationStatus(id, newStatus)
    await loadData()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('applicationsPage.updateError')
  } finally {
    draggedId.value = null
  }
}

function handleDragStart(event: DragEvent, id: number) {
  draggedId.value = id

  if (event.dataTransfer) {
    event.dataTransfer.effectAllowed = 'move'
    event.dataTransfer.setData('text/plain', String(id))
  }
}

function handleDrop(event: DragEvent, stage: Stage) {
  event.preventDefault()

  const transferredId = Number(event.dataTransfer?.getData('text/plain'))
  const id = Number.isFinite(transferredId) && transferredId > 0 ? transferredId : draggedId.value

  if (id !== null) void moveApplication(id, stage)
}

async function addApplication() {
  const candidate = selectedCandidate.value
  const jobId = newApplication.value.jobId

  if (!candidate || !jobId) {
    errorMessage.value = t('applicationsPage.selectRequired')
    return
  }

  saving.value = true
  errorMessage.value = ''

  try {
    await api.createApplication({
      candidate_id: candidate.id,
      job_id: jobId,
      source: 'Panel',
    })

    newApplication.value = { candidateId: null, jobId: null }
    showModal.value = false
    await loadData()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('applicationsPage.createError')
  } finally {
    saving.value = false
  }
}

function openCreateModal() {
  errorMessage.value = ''
  newApplication.value = { candidateId: null, jobId: null }
  showModal.value = true
}

onMounted(loadData)
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">{{ t('applicationsPage.eyebrow') }}</div>
        <h1>{{ t('applicationsPage.title') }}</h1>
        <p class="subtitle">{{ t('applicationsPage.subtitle') }}</p>
      </div>
      <button class="button button-primary" @click="openCreateModal">
        ＋ {{ t('applicationsPage.addApplication') }}
      </button>
    </header>

    <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
    <p v-if="loading" class="loading-message">{{ t('applicationsPage.loading') }}</p>

    <section class="summary">
      <article class="summary-card">
        <span class="summary-icon purple">▤</span>
        <div>
          <small>{{ t('applicationsPage.totalApplications') }}</small>
          <strong>{{ applications.length }}</strong>
        </div>
      </article>
      <article class="summary-card">
        <span class="summary-icon blue">◷</span>
        <div>
          <small>{{ t('applicationsPage.awaitingReview') }}</small>
          <strong>{{ reviewCount }}</strong>
        </div>
      </article>
      <article class="summary-card">
        <span class="summary-icon orange">◎</span>
        <div>
          <small>{{ t('applicationsPage.inInterview') }}</small>
          <strong>{{ interviewCount }}</strong>
        </div>
      </article>
      <article class="summary-card">
        <span class="summary-icon green">✓</span>
        <div>
          <small>{{ t('applicationsPage.hired') }}</small>
          <strong>{{ hiredCount }}</strong>
        </div>
      </article>
    </section>

    <section class="board-toolbar">
      <div>
        <h2>{{ t('applicationsPage.boardTitle') }}</h2>
        <p>{{ t('applicationsPage.boardDescription') }}</p>
      </div>
      <div class="search-box">
        <span>⌕</span>
        <input v-model="search" :placeholder="t('applicationsPage.searchPlaceholder')" />
      </div>
    </section>

    <section class="board">
      <div
        v-for="(stage, index) in stages"
        :key="stage"
        class="kanban-column"
        @dragover.prevent
        @drop="handleDrop($event, stage)"
      >
        <div class="column-heading">
          <div class="column-title">
            <span class="stage-dot" :class="'stage-' + index"></span>
            <strong>{{ stageLabel(stage) }}</strong>
            <span class="count">{{ stageItems(stage).length }}</span>
          </div>
          <span class="column-menu">•••</span>
        </div>

        <div class="column-content">
          <article
            v-for="item in stageItems(stage)"
            :key="item.id"
            class="candidate-card"
            :class="{ dragging: draggedId === item.id }"
            draggable="true"
            @dragstart="handleDragStart($event, item.id)"
            @dragend="draggedId = null"
            @click="selected = item"
          >
            <div class="card-top">
              <span class="avatar" :class="item.color">{{ item.initials }}</span>
              <span class="card-menu">•••</span>
            </div>
            <h3>{{ item.name }}</h3>
            <p class="position">{{ item.position }}</p>
            <div class="card-bottom">
              <span class="date">◷ {{ item.date }}</span>
              <span v-if="item.score" class="score">★ {{ item.score }}</span>
              <span v-else class="score pending">{{ t('applicationsPage.newLabel') }}</span>
            </div>
          </article>
          <div v-if="stageItems(stage).length === 0" class="empty-column">
            {{ t('applicationsPage.emptyStage') }}
          </div>
        </div>
        <button class="add-card" @click="openCreateModal">＋ {{ t('applicationsPage.addApplication') }}</button>
      </div>
    </section>

    <div v-if="selected" class="modal-backdrop" @click.self="selected = null">
      <section class="modal">
        <button class="modal-close" @click="selected = null">×</button>
        <div class="eyebrow">{{ t('applicationsPage.detailTitle') }}</div>
        <div class="detail-person">
          <span class="avatar large purple">{{ selected.initials }}</span>
          <div>
            <h2>{{ selected.name }}</h2>
            <p>{{ selected.position }}</p>
          </div>
        </div>
        <div class="detail-row">
          <span>{{ t('applicationsPage.email') }}</span>
          <strong>{{ selected.email }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('applicationsPage.applicationDate') }}</span>
          <strong>{{ selected.date }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('applicationsPage.evaluationScore') }}</span>
          <strong>{{ selected.score || t('applicationsPage.notEvaluated') }}</strong>
        </div>
        <label class="stage-label">{{ t('applicationsPage.applicationStage') }}</label>
        <select
          class="stage-select"
          :value="selected.stage"
          @change="
            (event) => {
              if (!selected) return
              const applicationId = selected.id
              moveApplication(applicationId, (event.target as HTMLSelectElement).value as Stage)
              selected = null
            }
          "
        >
          <option v-for="stage in stages" :key="stage" :value="stage">
            {{ stageLabel(stage) }}
          </option>
        </select>
        <button class="button button-primary full" @click="selected = null">
          {{ t('applicationsPage.close') }}
        </button>
      </section>
    </div>

    <div v-if="showModal" class="modal-backdrop" @click.self="showModal = false">
      <form class="modal" @submit.prevent="addApplication">
        <button type="button" class="modal-close" @click="showModal = false">×</button>
        <div class="eyebrow">{{ t('applicationsPage.newApplication') }}</div>
        <h2>{{ t('applicationsPage.addApplication') }}</h2>
        <p class="subtitle">{{ t('applicationsPage.createDescription') }}</p>

        <label>
          {{ t('applicationsPage.selectCandidate') }}
          <select v-model.number="newApplication.candidateId" required>
            <option :value="null" disabled>{{ t('applicationsPage.chooseCandidate') }}</option>
            <option v-for="candidate in candidates" :key="candidate.id" :value="candidate.id">
              {{ candidate.full_name }} — {{ candidate.email }}
            </option>
          </select>
        </label>

        <label>
          {{ t('applicationsPage.selectJob') }}
          <select v-model.number="newApplication.jobId" required>
            <option :value="null" disabled>{{ t('applicationsPage.choosePublishedJob') }}</option>
            <option v-for="job in publishedJobs" :key="job.id" :value="job.id">
              {{ job.title }}
            </option>
          </select>
        </label>

        <p v-if="publishedJobs.length === 0" class="loading-message">
          {{ t('applicationsPage.noPublishedJobs') }}
        </p>

        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showModal = false">
            {{ t('applicationsPage.cancel') }}
          </button>
          <button type="submit" class="button button-primary" :disabled="saving || publishedJobs.length === 0">
            {{ saving ? t('applicationsPage.saving') : t('applicationsPage.createApplication') }}
          </button>
        </div>
      </form>
    </div>
  </main>
</template>

<style scoped>
.error-message {
  color: #d34b4b;
  background: #fff0f0;
  border: 1px solid #ffd4d4;
  border-radius: 8px;
  padding: 10px 13px;
  margin: 0 0 14px;
  font-size: 12px;
}
.loading-message {
  color: var(--va-text-secondary);
  font-size: 12px;
  margin: 8px 0;
}
.button:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.page {
  padding: 8px 4px 32px;
  color: var(--va-text-primary);
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 24px;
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
.board-toolbar p {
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
.summary {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 25px;
}
.summary-card {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 16px;
  background: var(--va-background-element);
  border: 1px solid var(--va-background-border);
  border-radius: 11px;
}
.summary-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  font-size: 20px;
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
.summary-card div {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.summary-card small {
  font-size: 11px;
  color: var(--va-text-secondary);
}
.summary-card strong {
  font-size: 22px;
}
.board-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}
.board-toolbar h2 {
  font-size: 16px;
  margin: 0 0 5px;
}
.search-box {
  display: flex;
  align-items: center;
  gap: 9px;
  width: min(310px, 100%);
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
  height: 39px;
  font: inherit;
  font-size: 12px;
}
.board {
  display: grid;
  grid-template-columns: repeat(7, minmax(210px, 1fr));
  gap: 13px;
  overflow-x: auto;
  padding-bottom: 12px;
  align-items: start;
}
.kanban-column {
  background: var(--va-background-secondary);
  border: 1px solid var(--va-background-border);
  border-radius: 11px;
  padding: 12px;
  min-height: 350px;
}
.column-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 4px 1px 13px;
}
.column-title {
  display: flex;
  align-items: center;
  gap: 8px;
}
.column-title strong {
  font-size: 12px;
}
.stage-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #8c83ed;
}
.stage-1 {
  background: #4792df;
}
.stage-2 {
  background: #e99a48;
}
.stage-3 {
  background: #38a5a0;
}
.stage-4 {
  background: #35a56d;
}
.count {
  font-size: 10px;
  color: var(--va-text-secondary);
  background: var(--va-background-element);
  padding: 3px 7px;
  border-radius: 10px;
}
.column-menu,
.card-menu {
  color: var(--va-text-secondary);
  font-size: 12px;
}
.column-content {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-height: 235px;
}
.candidate-card {
  background: var(--va-background-element);
  border: 1px solid var(--va-background-border);
  border-radius: 9px;
  padding: 13px;
  cursor: grab;
  transition:
    box-shadow 0.15s,
    transform 0.15s;
}
.candidate-card:hover {
  box-shadow: 0 5px 18px #00000012;
  transform: translateY(-1px);
}
.candidate-card.dragging {
  opacity: 0.4;
}
.card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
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
.candidate-card h3 {
  font-size: 12px;
  margin: 12px 0 5px;
}
.position {
  font-size: 10px;
  color: var(--va-text-secondary);
  margin: 0;
  min-height: 28px;
  line-height: 1.5;
}
.card-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-top: 1px solid var(--va-background-border);
  margin-top: 11px;
  padding-top: 10px;
}
.date {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.score {
  font-size: 10px;
  color: #d79535;
  font-weight: 700;
}
.pending {
  color: #8b83d8;
}
.empty-column {
  font-size: 10px;
  text-align: center;
  color: var(--va-text-secondary);
  padding: 35px 5px;
}
.add-card {
  width: 100%;
  border: 1px dashed var(--va-background-border);
  border-radius: 7px;
  padding: 9px;
  margin-top: 11px;
  background: transparent;
  color: var(--va-text-secondary);
  font-size: 11px;
  cursor: pointer;
}
.add-card:hover {
  border-color: #8b83d8;
  color: #8b83d8;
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
  width: min(460px, 100%);
  max-height: 90vh;
  overflow: auto;
  box-shadow: 0 20px 60px #0003;
}
.modal h2 {
  font-size: 21px;
  margin: 0 0 8px;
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
.modal select,
.stage-select {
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
.detail-person {
  display: flex;
  align-items: center;
  gap: 13px;
  margin: 20px 0;
}
.avatar.large {
  width: 48px;
  height: 48px;
}
.detail-person h2 {
  margin: 0 0 5px;
}
.detail-person p {
  font-size: 12px;
  color: var(--va-text-secondary);
  margin: 0;
}
.detail-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 13px 0;
  border-bottom: 1px solid var(--va-background-border);
  font-size: 12px;
}
.detail-row span {
  color: var(--va-text-secondary);
}
.stage-label {
  display: block;
  margin: 17px 0 7px;
  font-size: 12px;
  font-weight: 650;
}
.stage-select {
  width: 100%;
}
.full {
  width: 100%;
  margin-top: 18px;
}
@media (max-width: 900px) {
  .summary {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (max-width: 600px) {
  .page-header,
  .board-toolbar {
    align-items: flex-start;
    flex-direction: column;
  }
  .search-box {
    width: 100%;
  }
  .board {
    grid-template-columns: repeat(7, 230px);
  }
}
</style>
