<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { api, type Application, type Candidate, type Job, type Interview } from '../../services/hireflow'

type InterviewStatus = 'scheduled' | 'completed' | 'cancelled' | 'no_show'

interface InterviewCard {
  id: number
  applicationId: number
  candidate: string
  candidateId: number
  initials: string
  position: string
  date: string
  time: string
  duration: string
  type: string
  interviewer: string
  status: string
  statusCode: InterviewStatus
}

const { t, locale } = useI18n()
const dateLocale = computed(() => (locale.value === 'tr' ? 'tr-TR' : 'en-GB'))

const today = new Date()
const selectedDate = ref(new Date(today.getFullYear(), today.getMonth(), today.getDate()))
const weekOffset = ref(0)
const showModal = ref(false)
const selectedInterview = ref<InterviewCard | null>(null)

const interviews = ref<InterviewCard[]>([])
const applications = ref<Application[]>([])
const candidates = ref<Candidate[]>([])
const jobs = ref<Job[]>([])

const loading = ref(false)
const saving = ref(false)
const errorMessage = ref('')

const form = ref({
  applicationId: null as number | null,
  date: '',
  time: '10:00',
  duration: '45 dk',
  type: 'technical',
})

const selectedApplication = computed(
  () => applications.value.find((item) => item.id === form.value.applicationId) ?? null,
)

const weekdays = computed(() =>
  locale.value === 'tr'
    ? ['Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt', 'Paz']
    : ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
)

function dateKey(date: Date) {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function mondayOf(date: Date) {
  const result = new Date(date)
  const day = (result.getDay() + 6) % 7
  result.setDate(result.getDate() - day)
  return result
}

function initialsOf(name: string) {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part.charAt(0).toLocaleUpperCase('tr-TR'))
    .join('')
}

function formatDuration(minutes: number) {
  return t('interviews.durationMinutes', { count: minutes })
}

function mapInterview(item: Interview): InterviewCard {
  const date = new Date(item.scheduled_at)
  const application = applications.value.find((entry) => entry.id === item.application_id)
  const candidate = candidates.value.find((entry) => entry.id === application?.candidate_id)
  const job = jobs.value.find((entry) => entry.id === application?.job_id)

  return {
    id: item.id,
    applicationId: item.application_id,
    candidate: candidate?.full_name ?? t('interviews.candidateFallback', { id: application?.candidate_id ?? '?' }),
    candidateId: application?.candidate_id ?? 0,
    initials: initialsOf(candidate?.full_name ?? t('interviews.candidate')),
    position: job?.title ?? t('interviews.positionFallback'),
    date: dateKey(date),
    time: date.toLocaleTimeString(dateLocale.value, { hour: '2-digit', minute: '2-digit', hour12: false }),
    duration: formatDuration(item.duration_minutes),
    type: item.interview_type,
    interviewer: item.interviewer_id ? t('interviews.assignedInterviewer') : t('interviews.unassignedInterviewer'),
    status: t(`interviews.status.${item.status}`),
    statusCode: item.status as InterviewStatus,
  }
}

const weekDays = computed(() => {
  const monday = mondayOf(selectedDate.value)
  monday.setDate(monday.getDate() + weekOffset.value * 7)

  return weekdays.value.map((label, index) => {
    const date = new Date(monday)
    date.setDate(monday.getDate() + index)

    return {
      label,
      date,
      key: dateKey(date),
      number: date.getDate(),
      interviews: interviews.value.filter((item) => item.date === dateKey(date) && item.statusCode !== 'cancelled')
        .length,
    }
  })
})

const weekLabel = computed(() => {
  const days = weekDays.value
  const first = days[0].date
  const last = days[6].date
  const monthYear = (date: Date) =>
    date.toLocaleDateString(dateLocale.value, {
      month: 'long',
      year: 'numeric',
    })

  return monthYear(first) === monthYear(last)
    ? `${first.getDate()} – ${last.getDate()} ${monthYear(last)}`
    : `${first.getDate()} ${monthYear(first)} – ${last.getDate()} ${monthYear(last)}`
})

const selectedDateKey = computed(() => dateKey(selectedDate.value))

const dayInterviews = computed(() =>
  interviews.value
    .filter((item) => item.date === selectedDateKey.value && item.statusCode !== 'cancelled')
    .sort((a, b) => a.time.localeCompare(b.time)),
)

const upcoming = computed(() =>
  interviews.value
    .filter((item) => item.statusCode === 'scheduled' && item.date >= dateKey(today))
    .sort((a, b) => `${a.date} ${a.time}`.localeCompare(`${b.date} ${b.time}`))
    .slice(0, 4),
)

const todayCount = computed(
  () => interviews.value.filter((item) => item.date === dateKey(today) && item.statusCode === 'scheduled').length,
)

const completedCount = computed(() => interviews.value.filter((item) => item.statusCode === 'completed').length)

function formatLongDate(date: Date) {
  return date.toLocaleDateString(dateLocale.value, {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })
}

async function loadData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [applicationData, candidateData, jobData, interviewData] = await Promise.all([
      api.applications(),
      api.candidates(),
      api.jobs(),
      api.interviews(),
    ])

    applications.value = applicationData
    candidates.value = candidateData
    jobs.value = jobData
    interviews.value = interviewData.map(mapInterview)

    if (selectedInterview.value) {
      selectedInterview.value = interviews.value.find((item) => item.id === selectedInterview.value?.id) ?? null
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('interviews.loadError')
  } finally {
    loading.value = false
  }
}

function openCreateModal() {
  errorMessage.value = ''
  form.value = {
    applicationId: null,
    date: selectedDateKey.value,
    time: '10:00',
    duration: '45 dk',
    type: 'technical',
  }
  showModal.value = true
}

async function addInterview() {
  const applicationId = form.value.applicationId

  if (!applicationId || !form.value.date || !form.value.time) {
    errorMessage.value = t('interviews.validationError')
    return
  }

  saving.value = true
  errorMessage.value = ''

  try {
    const scheduledAt = new Date(`${form.value.date}T${form.value.time}:00`)

    await api.createInterview({
      application_id: applicationId,
      scheduled_at: scheduledAt.toISOString(),
      duration_minutes: Number.parseInt(form.value.duration, 10),
      interview_type: form.value.type,
    })

    selectedDate.value = new Date(`${form.value.date}T12:00:00`)
    weekOffset.value = 0
    showModal.value = false

    await loadData()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('interviews.createError')
  } finally {
    saving.value = false
  }
}

async function cancelInterview(id: number) {
  errorMessage.value = ''

  try {
    await api.updateInterview(id, { status: 'cancelled' })
    selectedInterview.value = null
    await loadData()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('interviews.cancelError')
  }
}

onMounted(loadData)
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">{{ t('interviews.eyebrow') }}</div>
        <h1>{{ t('interviews.title') }}</h1>
        <p class="subtitle">{{ t('interviews.subtitle') }}</p>
      </div>
      <button class="button button-primary" @click="openCreateModal">{{ t('interviews.planInterview') }}</button>
    </header>

    <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
    <p v-if="loading" class="loading-message">{{ t('interviews.loading') }}</p>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">▦</span>
        <div>
          <small>{{ t('interviews.total') }}</small
          ><strong>{{ interviews.filter((i) => i.statusCode !== 'cancelled').length }}</strong
          ><small>{{ t('interviews.plannedMeetings') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">◷</span>
        <div>
          <small>{{ t('interviews.todayMeetings') }}</small
          ><strong>{{ todayCount }}</strong
          ><small>{{ t('interviews.today') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◎</span>
        <div>
          <small>{{ t('interviews.upcoming') }}</small
          ><strong>{{ upcoming.length }}</strong
          ><small>{{ t('interviews.toFollow') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div>
          <small>{{ t('interviews.completed') }}</small
          ><strong>{{ completedCount }}</strong
          ><small>{{ t('interviews.finalized') }}</small>
        </div>
      </article>
    </section>

    <div class="content-grid">
      <section class="panel calendar-panel">
        <div class="panel-heading">
          <div>
            <h2>{{ t('interviews.weeklyCalendar') }}</h2>
            <p>{{ weekLabel }}</p>
          </div>
          <div class="calendar-actions">
            <button class="icon-button" @click="weekOffset--">‹</button>
            <button
              class="button button-light"
              @click="
                () => {
                  weekOffset = 0
                  selectedDate = new Date(today.getFullYear(), today.getMonth(), today.getDate())
                }
              "
            >
              {{ t('interviews.today') }}
            </button>
            <button class="icon-button" @click="weekOffset++">›</button>
          </div>
        </div>

        <div class="week-grid">
          <button
            v-for="day in weekDays"
            :key="day.key"
            class="day-cell"
            :class="{ selected: selectedDateKey === day.key, 'is-today': dateKey(today) === day.key }"
            @click="selectedDate = day.date"
          >
            <span>{{ day.label }}</span>
            <strong>{{ day.number }}</strong>
            <i v-if="day.interviews > 0">{{ day.interviews }} {{ t('interviews.meetingUnit') }}</i>
            <i v-else class="no-meeting">—</i>
          </button>
        </div>

        <div class="day-heading">
          <div>
            <h3>{{ formatLongDate(selectedDate) }}</h3>
            <p>{{ t('interviews.plannedCount', { count: dayInterviews.length }) }}</p>
          </div>
          <button
            class="button button-light"
            @click="
              () => {
                form.date = selectedDateKey
                showModal = true
              }
            "
          >
            {{ t('interviews.add') }}
          </button>
        </div>

        <div v-if="dayInterviews.length" class="timeline">
          <article v-for="item in dayInterviews" :key="item.id" class="timeline-item" @click="selectedInterview = item">
            <div class="time">{{ item.time }}</div>
            <div class="timeline-line"><span></span></div>
            <div class="meeting-card">
              <div class="meeting-top">
                <strong>{{ item.candidate }}</strong
                ><span class="meeting-type">{{ item.type }}</span>
              </div>
              <p>{{ item.position }}</p>
              <div class="meeting-bottom">
                <span>◷ {{ item.duration }}</span
                ><span>{{ t('interviews.interviewer') }}: {{ item.interviewer }}</span>
              </div>
            </div>
          </article>
        </div>
        <div v-else class="empty-day">
          <span>▦</span>
          <strong>{{ t('interviews.noMeetingsToday') }}</strong>
          <p>{{ t('interviews.emptyDayHint') }}</p>
          <button
            class="button button-primary"
            @click="
              () => {
                form.date = selectedDateKey
                showModal = true
              }
            "
          >
            {{ t('interviews.planInterview') }}
          </button>
        </div>
      </section>

      <aside class="panel upcoming-panel">
        <div class="panel-heading">
          <div>
            <h2>{{ t('interviews.upcomingTitle') }}</h2>
            <p>{{ t('interviews.nextMeetings') }}</p>
          </div>
          <span class="upcoming-count">{{ upcoming.length }}</span>
        </div>
        <article v-for="item in upcoming" :key="item.id" class="upcoming-item" @click="selectedInterview = item">
          <div class="upcoming-date">
            <strong>{{ new Date(`${item.date}T12:00:00`).getDate() }}</strong>
            <span>{{ new Date(`${item.date}T12:00:00`).toLocaleDateString(dateLocale, { month: 'short' }) }}</span>
          </div>
          <div class="upcoming-info">
            <strong>{{ item.candidate }}</strong>
            <span>{{ item.position }}</span>
            <small>{{ item.time }} · {{ item.duration }}</small>
          </div>
        </article>
        <div v-if="upcoming.length === 0" class="empty-upcoming">{{ t('interviews.noUpcoming') }}</div>
        <button
          class="all-button"
          @click="
            () => {
              weekOffset = 0
              selectedDate = new Date(today.getFullYear(), today.getMonth(), today.getDate())
            }
          "
        >
          {{ t('interviews.backToWeek') }} →
        </button>
      </aside>
    </div>

    <div v-if="selectedInterview" class="modal-backdrop" @click.self="selectedInterview = null">
      <section class="modal">
        <button class="modal-close" @click="selectedInterview = null">×</button>
        <div class="eyebrow">{{ t('interviews.details') }}</div>
        <h2>{{ selectedInterview.candidate }}</h2>
        <p class="subtitle">{{ selectedInterview.position }}</p>
        <div class="detail-row">
          <span>{{ t('interviews.date') }}</span
          ><strong>{{ selectedInterview.date }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('interviews.time') }}</span
          ><strong>{{ selectedInterview.time }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('interviews.duration') }}</span
          ><strong>{{ selectedInterview.duration }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('interviews.interviewType') }}</span
          ><strong>{{ selectedInterview.type }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('interviews.interviewer') }}</span
          ><strong>{{ selectedInterview.interviewer }}</strong>
        </div>
        <div class="modal-actions">
          <button class="button button-light" @click="selectedInterview = null">{{ t('interviews.close') }}</button>
          <button
            v-if="selectedInterview.statusCode === 'scheduled'"
            class="button button-danger"
            @click="cancelInterview(selectedInterview.id)"
          >
            {{ t('interviews.cancelInterview') }}
          </button>
        </div>
      </section>
    </div>

    <div v-if="showModal" class="modal-backdrop" @click.self="showModal = false">
      <form class="modal" @submit.prevent="addInterview">
        <button type="button" class="modal-close" @click="showModal = false">×</button>
        <div class="eyebrow">{{ t('interviews.newInterview') }}</div>
        <h2>{{ t('interviews.planInterview') }}</h2>
        <p class="subtitle">{{ t('interviews.formSubtitle') }}</p>
        <label
          >{{ t('interviews.selectCandidate') }}
          <select v-model.number="form.applicationId" required>
            <option :value="null" disabled>{{ t('interviews.selectApplication') }}</option>
            <option v-for="application in applications" :key="application.id" :value="application.id">
              {{
                candidates.find((candidate) => candidate.id === application.candidate_id)?.full_name ??
                t('interviews.candidate')
              }}
              — {{ jobs.find((job) => job.id === application.job_id)?.title ?? t('interviews.position') }}
            </option>
          </select>
        </label>
        <label
          >{{ t('interviews.position') }}
          <input
            :value="jobs.find((job) => job.id === selectedApplication?.job_id)?.title ?? ''"
            readonly
            :placeholder="t('interviews.selectApplicationFirst')"
          />
        </label>
        <div class="form-row">
          <label>{{ t('interviews.date') }}<input v-model="form.date" type="date" required /></label>
          <label>{{ t('interviews.time') }}<input v-model="form.time" type="time" required /></label>
        </div>
        <div class="form-row">
          <label
            >{{ t('interviews.duration')
            }}<select v-model="form.duration">
              <option value="30 dk">{{ t('interviews.durationMinutes', { count: 30 }) }}</option>
              <option value="45 dk">{{ t('interviews.durationMinutes', { count: 45 }) }}</option>
              <option value="60 dk">{{ t('interviews.durationMinutes', { count: 60 }) }}</option>
              <option value="90 dk">{{ t('interviews.durationMinutes', { count: 90 }) }}</option>
            </select></label
          >
          <label
            >{{ t('interviews.interviewType')
            }}<select v-model="form.type">
              <option value="technical">{{ t('interviews.types.technical') }}</option>
              <option value="hr">{{ t('interviews.types.hr') }}</option>
              <option value="portfolio">{{ t('interviews.types.portfolio') }}</option>
              <option value="manager">{{ t('interviews.types.manager') }}</option>
            </select></label
          >
        </div>

        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showModal = false">
            {{ t('interviews.discard') }}</button
          ><button type="submit" class="button button-primary" :disabled="saving">
            {{ saving ? t('interviews.saving') : t('interviews.saveInterview') }}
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
.button {
  border: 0;
  border-radius: 8px;
  padding: 10px 14px;
  font-weight: 650;
  font-size: 11px;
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
.button-danger {
  background: #fff0f0;
  color: #d65353;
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
  padding: 17px;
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
.content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 310px;
  gap: 18px;
  align-items: start;
}
.panel {
  padding: 21px;
}
.panel-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
}
.panel-heading h2 {
  font-size: 16px;
  margin: 0 0 5px;
}
.calendar-actions {
  display: flex;
  align-items: center;
  gap: 6px;
}
.icon-button {
  width: 32px;
  height: 32px;
  border: 1px solid var(--va-background-border);
  border-radius: 7px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font-size: 20px;
  cursor: pointer;
}
.week-grid {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 7px;
}
.day-cell {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 12px 3px;
  border: 1px solid var(--va-background-border);
  border-radius: 9px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  cursor: pointer;
}
.day-cell > span {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.day-cell strong {
  font-size: 18px;
}
.day-cell i {
  font-style: normal;
  font-size: 9px;
  color: #7367f0;
  min-height: 12px;
}
.day-cell .no-meeting {
  color: var(--va-text-secondary);
}
.day-cell.selected {
  background: #7367f0;
  border-color: #7367f0;
  color: white;
}
.day-cell.selected span,
.day-cell.selected i {
  color: white;
}
.day-cell.is-today:not(.selected) {
  border-color: #7367f0;
}
.day-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 27px 0 18px;
  gap: 10px;
}
.day-heading h3 {
  font-size: 14px;
  margin: 0 0 5px;
  text-transform: capitalize;
}
.day-heading p {
  font-size: 11px;
  color: var(--va-text-secondary);
  margin: 0;
}
.timeline {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.timeline-item {
  display: grid;
  grid-template-columns: 45px 14px minmax(0, 1fr);
  gap: 9px;
  cursor: pointer;
}
.time {
  font-size: 11px;
  font-weight: 700;
  padding-top: 14px;
}
.timeline-line {
  position: relative;
  display: flex;
  justify-content: center;
}
.timeline-line:before {
  content: '';
  position: absolute;
  top: 0;
  bottom: -15px;
  width: 1px;
  background: var(--va-background-border);
}
.timeline-item:last-child .timeline-line:before {
  display: none;
}
.timeline-line span {
  position: relative;
  margin-top: 17px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #7367f0;
  z-index: 1;
}
.meeting-card {
  padding: 13px;
  border: 1px solid var(--va-background-border);
  border-radius: 9px;
  background: var(--va-background-secondary);
}
.meeting-top {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: center;
}
.meeting-top strong {
  font-size: 12px;
}
.meeting-type {
  font-size: 9px;
  color: #7367f0;
  background: #eeeaff;
  padding: 5px 7px;
  border-radius: 12px;
}
.meeting-card p {
  font-size: 11px;
  color: var(--va-text-secondary);
  margin: 7px 0 10px;
}
.meeting-bottom {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 8px;
  font-size: 10px;
  color: var(--va-text-secondary);
}
.empty-day {
  display: flex;
  align-items: center;
  flex-direction: column;
  padding: 35px 10px;
  text-align: center;
}
.empty-day > span {
  font-size: 30px;
  color: #8b83d8;
  margin-bottom: 10px;
}
.empty-day strong {
  font-size: 13px;
}
.empty-day p {
  font-size: 11px;
  color: var(--va-text-secondary);
  margin: 7px 0 15px;
}
.upcoming-count {
  background: #eeeaff;
  color: #7367f0;
  padding: 5px 9px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
}
.upcoming-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 0;
  border-bottom: 1px solid var(--va-background-border);
  cursor: pointer;
}
.upcoming-date {
  width: 43px;
  height: 47px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  border-radius: 8px;
  background: var(--va-background-secondary);
}
.upcoming-date strong {
  font-size: 17px;
}
.upcoming-date span {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.upcoming-info {
  display: flex;
  flex-direction: column;
  gap: 5px;
  min-width: 0;
}
.upcoming-info strong {
  font-size: 12px;
}
.upcoming-info span {
  font-size: 10px;
  color: var(--va-text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.upcoming-info small {
  font-size: 10px;
  color: #7367f0;
}
.empty-upcoming {
  padding: 25px 5px;
  text-align: center;
  color: var(--va-text-secondary);
  font-size: 11px;
}
.all-button {
  width: 100%;
  border: 0;
  background: transparent;
  color: #7367f0;
  font-size: 11px;
  font-weight: 700;
  padding: 15px 0 2px;
  cursor: pointer;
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
  padding: 27px;
  width: min(490px, 100%);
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
  font-size: 11px;
  font-weight: 650;
  margin-top: 15px;
  flex: 1;
  min-width: 0;
}
.modal input,
.modal select {
  height: 39px;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 10px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font: inherit;
  font-weight: 400;
  min-width: 0;
}
.form-row {
  display: flex;
  gap: 12px;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 23px;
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
@media (max-width: 1050px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
  .upcoming-panel {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0 15px;
  }
  .upcoming-panel > .panel-heading {
    grid-column: 1/-1;
  }
}
@media (max-width: 700px) {
  .page-header {
    align-items: flex-start;
    flex-direction: column;
  }
  .stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .panel {
    padding: 14px;
  }
  .week-grid {
    gap: 3px;
  }
  .day-cell {
    padding: 10px 1px;
  }
  .day-cell > span {
    font-size: 9px;
  }
  .day-cell strong {
    font-size: 15px;
  }
  .day-cell i {
    font-size: 8px;
  }
  .upcoming-panel {
    display: block;
  }
  .form-row {
    flex-direction: column;
    gap: 0;
  }
}
</style>
