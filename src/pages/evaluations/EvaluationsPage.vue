<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  api,
  type Evaluation as ApiEvaluation,
  type Candidate as ApiCandidate,
  type Application as ApiApplication,
  type Job as ApiJob,
} from '../../services/hireflow'

interface Evaluation {
  id: number
  applicationId: number
  candidateId: number
  name: string
  initials: string
  position: string
  interviewer: string
  date: string
  technical: number
  communication: number
  problemSolving: number
  culture: number
  recommendation: string
  strengths: string
  improvements: string
  notes: string
}

const { t, locale } = useI18n()

const evaluations = ref<Evaluation[]>([])
const candidates = ref<ApiCandidate[]>([])
const applications = ref<ApiApplication[]>([])
const jobs = ref<ApiJob[]>([])

const loading = ref(false)
const saving = ref(false)
const errorMessage = ref('')

const search = ref('')
const filter = ref('Tümü')
const selected = ref<Evaluation | null>(null)
const showForm = ref(false)

const form = ref({
  applicationId: null as number | null,
  technical: 3,
  communication: 3,
  problemSolving: 3,
  culture: 3,
  strengths: '',
  improvements: '',
  notes: '',
})

const initialsOf = (name: string) =>
  name
    .trim()
    .split(/\s+/)
    .map((part) => part[0] ?? '')
    .slice(0, 2)
    .join('')
    .toLocaleUpperCase('tr-TR')

const formatDate = (value: string) =>
  new Date(value).toLocaleDateString(locale.value === 'gb' ? 'en-GB' : 'tr-TR', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })

const applicationOptions = computed(() =>
  applications.value.map((application) => {
    const candidate = candidates.value.find((item) => item.id === application.candidate_id)
    const job = jobs.value.find((item) => item.id === application.job_id)

    return {
      id: application.id,
      candidateId: application.candidate_id,
      name: candidate?.full_name ?? `Aday #${application.candidate_id}`,
      position: job?.title ?? `İlan #${application.job_id}`,
      email: candidate?.email ?? '',
    }
  }),
)

const selectedApplication = computed(
  () => applicationOptions.value.find((item) => item.id === form.value.applicationId) ?? null,
)

function recommendationOf(score: number) {
  if (score >= 90) return 'Kesinlikle olumlu'
  if (score >= 75) return 'Olumlu'
  if (score >= 60) return 'Kararsız'
  return 'Olumsuz'
}

function recommendationLabel(value: string) {
  const labels: Record<string, string> = {
    'Kesinlikle olumlu': t('evaluationsPage.decisions.strongPositive'),
    Olumlu: t('evaluationsPage.decisions.positive'),
    Kararsız: t('evaluationsPage.decisions.uncertain'),
    Olumsuz: t('evaluationsPage.decisions.negative'),
    'Değerlendirme bekliyor': t('evaluationsPage.decisions.waiting'),
  }
  return labels[value] ?? value
}

function mapEvaluation(item: ApiEvaluation): Evaluation {
  const application = applications.value.find((app) => app.id === item.application_id)
  const candidate = candidates.value.find((person) => person.id === application?.candidate_id)
  const job = jobs.value.find((position) => position.id === application?.job_id)

  const name = candidate?.full_name ?? `Aday #${application?.candidate_id ?? item.application_id}`

  return {
    id: item.id,
    applicationId: item.application_id,
    candidateId: application?.candidate_id ?? 0,
    name,
    initials: initialsOf(name),
    position: job?.title ?? 'Pozisyon bilgisi yok',
    interviewer: `Kullanıcı #${item.evaluator_id}`,
    date: formatDate(item.created_at),
    technical: item.technical_score,
    communication: item.communication_score,
    problemSolving: item.experience_score,
    culture: item.culture_score,
    recommendation: recommendationOf(item.overall_score),
    strengths: '',
    improvements: '',
    notes: item.comments ?? '',
  }
}

async function loadData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [evaluationData, applicationData, candidateData, jobData] = await Promise.all([
      api.evaluations(),
      api.applications(),
      api.candidates(),
      api.jobs(),
    ])

    applications.value = applicationData
    candidates.value = candidateData
    jobs.value = jobData
    evaluations.value = evaluationData.map(mapEvaluation)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('evaluationsPage.errors.load')
  } finally {
    loading.value = false
  }
}

const average = (item: Evaluation) =>
  Math.round((item.technical + item.communication + item.problemSolving + item.culture) / 4)

const filtered = computed(() =>
  evaluations.value.filter((item) => {
    const matchesSearch = `${item.name} ${item.position} ${item.interviewer}`
      .toLocaleLowerCase('tr-TR')
      .includes(search.value.toLocaleLowerCase('tr-TR'))

    const filterMap: Record<string, string> = {
      [t('evaluationsPage.filters.all')]: 'Tümü',
      [t('evaluationsPage.decisions.positive')]: 'Olumlu',
      [t('evaluationsPage.decisions.strongPositive')]: 'Kesinlikle olumlu',
      [t('evaluationsPage.decisions.uncertain')]: 'Kararsız',
      [t('evaluationsPage.decisions.negative')]: 'Olumsuz',
      [t('evaluationsPage.decisions.waiting')]: 'Değerlendirme bekliyor',
    }
    const selectedFilter = filterMap[filter.value] ?? filter.value
    const matchesFilter =
      selectedFilter === 'Tümü' ||
      (selectedFilter === 'Olumlu' &&
        (item.recommendation === 'Olumlu' || item.recommendation === 'Kesinlikle olumlu')) ||
      item.recommendation === selectedFilter

    return matchesSearch && matchesFilter
  }),
)

const averageScore = computed(() =>
  evaluations.value.length
    ? Math.round(evaluations.value.reduce((sum, item) => sum + average(item), 0) / evaluations.value.length)
    : 0,
)

const positiveCount = computed(
  () =>
    evaluations.value.filter((item) => item.recommendation === 'Olumlu' || item.recommendation === 'Kesinlikle olumlu')
      .length,
)

const uncertainCount = computed(() => evaluations.value.filter((item) => item.recommendation === 'Kararsız').length)

function scoreClass(score: number) {
  if (score >= 85) return 'excellent'
  if (score >= 70) return 'good'
  if (score >= 50) return 'average'
  return 'low'
}

function resetForm() {
  form.value = {
    applicationId: null,
    technical: 3,
    communication: 3,
    problemSolving: 3,
    culture: 3,
    strengths: '',
    improvements: '',
    notes: '',
  }
}

async function createEvaluation() {
  if (!form.value.applicationId) {
    errorMessage.value = t('evaluationsPage.errors.applicationRequired')
    return
  }

  saving.value = true
  errorMessage.value = ''

  try {
    const comments = [
      form.value.strengths ? `Güçlü yönler: ${form.value.strengths}` : '',
      form.value.improvements ? `Gelişim alanları: ${form.value.improvements}` : '',
      form.value.notes ? `Notlar: ${form.value.notes}` : '',
    ]
      .filter(Boolean)
      .join('\n\n')

    await api.createEvaluation({
      application_id: form.value.applicationId,
      technical_score: form.value.technical * 20,
      communication_score: form.value.communication * 20,
      experience_score: form.value.problemSolving * 20,
      culture_score: form.value.culture * 20,
      comments: comments || undefined,
    })

    await loadData()
    selected.value = evaluations.value[0] ?? null
    showForm.value = false
    resetForm()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('evaluationsPage.errors.save')
  } finally {
    saving.value = false
  }
}

onMounted(loadData)
</script>
<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">{{ t('evaluationsPage.eyebrow') }}</div>
        <h1>{{ t('evaluationsPage.title') }}</h1>
        <p class="subtitle">{{ t('evaluationsPage.subtitle') }}</p>
      </div>
      <button class="button button-primary" @click="showForm = true">{{ t('evaluationsPage.add') }}</button>
    </header>
    <div v-if="errorMessage" class="error-message">
      {{ errorMessage }}
    </div>

    <div v-if="loading" class="subtitle">{{ t('evaluationsPage.loading') }}</div>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">◎</span>
        <div>
          <small>{{ t('evaluationsPage.stats.total') }}</small
          ><strong>{{ evaluations.length }}</strong
          ><small>{{ t('evaluationsPage.stats.allCandidates') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">★</span>
        <div>
          <small>{{ t('evaluationsPage.stats.average') }}</small
          ><strong>{{ averageScore }}/100</strong><small>{{ t('evaluationsPage.stats.performance') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">✓</span>
        <div>
          <small>{{ t('evaluationsPage.stats.positive') }}</small
          ><strong>{{ positiveCount }}</strong
          ><small
            >{{ evaluations.length ? Math.round((positiveCount / evaluations.length) * 100) : 0 }}%
            {{ t('evaluationsPage.stats.positiveRate') }}</small
          >
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◷</span>
        <div>
          <small>{{ t('evaluationsPage.stats.uncertain') }}</small
          ><strong>{{ uncertainCount }}</strong
          ><small>{{ t('evaluationsPage.stats.needsReview') }}</small>
        </div>
      </article>
    </section>

    <section class="panel">
      <div class="panel-heading">
        <div>
          <h2>{{ t('evaluationsPage.records.title') }}</h2>
          <p>{{ filtered.length }} {{ t('evaluationsPage.records.listed') }}</p>
        </div>
        <button
          class="button button-light"
          @click="
            () => {
              search = ''
              filter = 'Tümü'
            }
          "
        >
          {{ t('evaluationsPage.records.clear') }}
        </button>
      </div>

      <div class="toolbar">
        <div class="search-box">
          <span>⌕</span><input v-model="search" placeholderr="{{ t('evaluationsPage.records.search') }}" />
        </div>
        <select :value="filter" class="filter-select" @change="filter = ($event.target as HTMLSelectElement).value">
          <option>{{ t('evaluationsPage.filters.all') }}</option>
          <option>{{ t('evaluationsPage.decisions.positive') }}</option>
          <option>{{ t('evaluationsPage.decisions.strongPositive') }}</option>
          <option>{{ t('evaluationsPage.decisions.uncertain') }}</option>
          <option>{{ t('evaluationsPage.decisions.negative') }}</option>
          <option>{{ t('evaluationsPage.decisions.waiting') }}</option>
        </select>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>{{ t('evaluationsPage.table.candidate') }}</th>
              <th>{{ t('evaluationsPage.table.position') }}</th>
              <th>{{ t('evaluationsPage.table.score') }}</th>
              <th>{{ t('evaluationsPage.table.evaluator') }}</th>
              <th>{{ t('evaluationsPage.table.date') }}</th>
              <th>{{ t('evaluationsPage.table.decision') }}</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in filtered" :key="item.id" @click="selected = item">
              <td>
                <div class="person">
                  <span class="avatar">{{ item.initials }}</span
                  ><strong>{{ item.name }}</strong>
                </div>
              </td>
              <td>{{ item.position }}</td>
              <td>
                <span class="score" :class="scoreClass(average(item))">{{ average(item) }}/100</span>
              </td>
              <td>{{ item.interviewer }}</td>
              <td>{{ item.date }}</td>
              <td>
                <span
                  class="decision"
                  :class="
                    item.recommendation === 'Olumsuz'
                      ? 'negative'
                      : item.recommendation === 'Kararsız'
                        ? 'neutral'
                        : item.recommendation === 'Değerlendirme bekliyor'
                          ? 'waiting'
                          : 'positive'
                  "
                  >{{ recommendationLabel(item.recommendation) }}</span
                >
              </td>
              <td><button class="more" @click.stop="selected = item">•••</button></td>
            </tr>
            <tr v-if="filtered.length === 0">
              <td colspan="7" class="empty">{{ t('evaluationsPage.records.empty') }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <div v-if="selected" class="modal-backdrop" @click.self="selected = null">
      <section class="modal detail-modal">
        <button class="modal-close" @click="selected = null">×</button>
        <div class="eyebrow">{{ t('evaluationsPage.detail.eyebrow') }}</div>
        <h2>{{ selected.name }}</h2>
        <p class="subtitle">{{ selected.position }} · {{ selected.date }}</p>

        <div class="overall-score">
          <strong :class="scoreClass(average(selected))">{{ average(selected) }}</strong>
          <div>
            <b>{{ t('evaluationsPage.detail.overall') }}</b
            ><span>{{ t('evaluationsPage.detail.outOf100') }}</span>
          </div>
        </div>

        <h3>{{ t('evaluationsPage.detail.criteria') }}</h3>
        <div
          v-for="criterion in [
            { label: t('evaluationsPage.criteria.technical'), score: selected.technical },
            { label: t('evaluationsPage.criteria.communication'), score: selected.communication },
            { label: t('evaluationsPage.criteria.problemSolving'), score: selected.problemSolving },
            { label: t('evaluationsPage.criteria.culture'), score: selected.culture },
          ]"
          :key="criterion.label"
          class="criterion"
        >
          <div>
            <span>{{ criterion.label }}</span
            ><strong>{{ criterion.score }}/100</strong>
          </div>
          <div class="progress"><span :style="{ width: criterion.score + '%' }"></span></div>
        </div>

        <div class="detail-block">
          <h3>{{ t('evaluationsPage.detail.strengths') }}</h3>
          <p>{{ selected.strengths || t('evaluationsPage.detail.noNotes') }}</p>
        </div>
        <div class="detail-block">
          <h3>{{ t('evaluationsPage.detail.improvements') }}</h3>
          <p>{{ selected.improvements || t('evaluationsPage.detail.noNotes') }}</p>
        </div>
        <div class="detail-block">
          <h3>{{ t('evaluationsPage.detail.notes') }}</h3>
          <p>{{ selected.notes || t('evaluationsPage.detail.noNotes') }}</p>
        </div>
        <div class="detail-row">
          <span>{{ t('evaluationsPage.detail.evaluator') }}</span
          ><strong>{{ selected.interviewer }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('evaluationsPage.detail.recommendation') }}</span
          ><strong>{{ recommendationLabel(selected.recommendation) }}</strong>
        </div>
        <button class="button button-primary full" @click="selected = null">{{ t('evaluationsPage.close') }}</button>
      </section>
    </div>

    <div v-if="showForm" class="modal-backdrop" @click.self="showForm = false">
      <form class="modal form-modal" @submit.prevent="createEvaluation">
        <button type="button" class="modal-close" @click="showForm = false">×</button>
        <div class="eyebrow">{{ t('evaluationsPage.form.eyebrow') }}</div>
        <h2>{{ t('evaluationsPage.form.title') }}</h2>
        <p class="subtitle">{{ t('evaluationsPage.form.subtitle') }}</p>

        <label>
          {{ t('evaluationsPage.form.application') }}
          <select v-model.number="form.applicationId" required>
            <option :value="null" disabled>{{ t('evaluationsPage.form.application') }}</option>
            <option v-for="application in applicationOptions" :key="application.id" :value="application.id">
              {{ application.name }} — {{ application.position }}
            </option>
          </select>
        </label>

        <label>
          Pozisyon
          <input
            :value="selectedApplication?.position ?? ''"
            readonly
            placeholder="{{ t('evaluationsPage.form.chooseFirst') }}"
          />
        </label>

        <p class="subtitle">{{ t('evaluationsPage.form.signedInUser') }}</p>

        <div class="rating-section">
          <h3>{{ t('evaluationsPage.detail.criteria') }}</h3>
          <label
            v-for="criterion in [
              { key: 'technical', label: t('evaluationsPage.criteria.technical') },
              { key: 'communication', label: t('evaluationsPage.criteria.communication') },
              { key: 'problemSolving', label: t('evaluationsPage.criteria.problemSolving') },
              { key: 'culture', label: t('evaluationsPage.criteria.culture') },
            ]"
            :key="criterion.key"
            class="rating-row"
          >
            <span>{{ criterion.label }}</span>
            <select v-model.number="form[criterion.key as keyof typeof form]">
              <option :value="1">1 - {{ t('evaluationsPage.ratings.weak') }}</option>
              <option :value="2">2 - {{ t('evaluationsPage.ratings.needsWork') }}</option>
              <option :value="3">3 - {{ t('evaluationsPage.ratings.average') }}</option>
              <option :value="4">4 - {{ t('evaluationsPage.ratings.good') }}</option>
              <option :value="5">5 - {{ t('evaluationsPage.ratings.excellent') }}</option>
            </select>
          </label>
        </div>

        <label
          >{{ t('evaluationsPage.form.strengths')
          }}<textarea
            v-model="form.strengths"
            rows="2"
            placeholder="{{ t('evaluationsPage.form.strengthsPlaceholder') }}"
          />
        </label>
        <label
          >{{ t('evaluationsPage.form.improvements')
          }}<textarea
            v-model="form.improvements"
            rows="2"
            placeholder="{{ t('evaluationsPage.form.improvementsPlaceholder') }}"
          />
        </label>
        <label
          >{{ t('evaluationsPage.form.notes')
          }}<textarea v-model="form.notes" rows="3" placeholder="{{ t('evaluationsPage.form.notesPlaceholder') }}" />
        </label>
        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showForm = false">
            {{ t('evaluationsPage.form.cancel') }}</button
          ><button type="submit" class="button button-primary" :disabled="saving">
            {{ saving ? t('evaluationsPage.form.saving') : t('evaluationsPage.form.submit') }}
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
  margin-bottom: 25px;
}
.error-message {
  padding: 12px 15px;
  margin-bottom: 16px;
  border-radius: 8px;
  background: #ffe9e9;
  color: #c33;
  font-size: 12px;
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
  padding: 11px 15px;
  font-weight: 650;
  font-size: 12px;
  cursor: pointer;
}
.button-primary {
  background: #7367f0;
  color: white;
}
.button-light {
  background: var(--va-background-secondary);
  color: var(--va-text-primary);
}
.stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 22px;
}
.stat-card,
.panel {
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
.stat-icon {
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
  font-size: 22px;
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
  min-width: 190px;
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
.person strong {
  font-size: 12px;
}
.avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: #eeeaff;
  color: #7668e8;
  font-size: 11px;
  font-weight: 750;
}
.score {
  font-weight: 800;
  font-size: 12px;
}
.excellent {
  color: #26945c;
}
.good {
  color: #4388dc;
}
.average {
  color: #d79535;
}
.low {
  color: #d65353;
}
.decision {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 20px;
  font-size: 10px;
  font-weight: 700;
}
.positive {
  background: #e5f8ee;
  color: #26945c;
}
.negative {
  background: #ffe9e9;
  color: #d45c5c;
}
.neutral {
  background: #fff1e4;
  color: #d78a3d;
}
.waiting {
  background: #eeeaff;
  color: #7668e8;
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
  width: min(490px, 100%);
  max-height: 90vh;
  overflow: auto;
  box-shadow: 0 20px 60px #0003;
}
.detail-modal {
  width: min(540px, 100%);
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
  font-size: 11px;
  font-weight: 650;
  margin-top: 15px;
}
.modal input,
.modal select,
.modal textarea {
  width: 100%;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 10px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font: inherit;
  font-weight: 400;
  min-width: 0;
}
.modal input,
.modal select {
  height: 40px;
  padding: 0 10px;
}
.modal textarea {
  resize: vertical;
}
.rating-section {
  margin-top: 20px;
  padding: 15px;
  border: 1px solid var(--va-background-border);
  border-radius: 9px;
}
.rating-section h3,
.detail-block h3 {
  font-size: 12px;
  margin: 0 0 12px;
}
.modal .rating-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 10px;
}
.rating-row span {
  font-size: 11px;
}
.rating-row select {
  width: 145px;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 24px;
}
.overall-score {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 17px;
  margin: 20px 0;
  background: var(--va-background-secondary);
  border-radius: 10px;
}
.overall-score > strong {
  font-size: 36px;
}
.overall-score div {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.overall-score b {
  font-size: 12px;
}
.overall-score span {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.detail-modal > h3 {
  font-size: 13px;
  margin: 20px 0 13px;
}
.criterion {
  margin: 13px 0;
}
.criterion > div:first-child {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  margin-bottom: 7px;
}
.progress {
  height: 7px;
  background: var(--va-background-secondary);
  border-radius: 10px;
  overflow: hidden;
}
.progress span {
  display: block;
  height: 100%;
  background: #7367f0;
  border-radius: 10px;
}
.detail-block {
  padding: 14px 0;
  border-bottom: 1px solid var(--va-background-border);
}
.detail-block h3 {
  margin-bottom: 6px;
}
.detail-block p {
  font-size: 11px;
  color: var(--va-text-secondary);
  line-height: 1.6;
  margin: 0;
}
.detail-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 13px 0;
  border-bottom: 1px solid var(--va-background-border);
  font-size: 11px;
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
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
@media (max-width: 600px) {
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
  .modal {
    padding: 22px;
  }
}
</style>
