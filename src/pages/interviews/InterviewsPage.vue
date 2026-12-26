<script setup lang="ts">
import { computed, ref } from 'vue'
import { useHireFlowStore, type Interview } from '../../stores/hireflow'

const store = useHireFlowStore()
const today = new Date()
const selectedDate = ref(new Date(today.getFullYear(), today.getMonth(), today.getDate()))
const weekOffset = ref(0)
const showModal = ref(false)
const selectedInterview = ref<Interview | null>(null)
const interviews = computed(() => store.interviews)
const candidates = computed(() => store.candidates)

const form = ref({
  candidateId: null as number | null,
  date: '',
  time: '10:00',
  duration: '45 dk',
  type: 'Teknik mülakat',
  interviewer: '',
})

const selectedCandidate = computed(
  () => candidates.value.find((candidate) => candidate.id === form.value.candidateId) ?? null,
)

const weekdays = ['Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt', 'Paz']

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

const weekDays = computed(() => {
  const monday = mondayOf(selectedDate.value)
  monday.setDate(monday.getDate() + weekOffset.value * 7)
  return weekdays.map((label, index) => {
    const date = new Date(monday)
    date.setDate(monday.getDate() + index)
    return {
      label,
      date,
      key: dateKey(date),
      number: date.getDate(),
      interviews: interviews.value.filter((item) => item.date === dateKey(date) && item.status !== 'İptal').length,
    }
  })
})

const weekLabel = computed(() => {
  const days = weekDays.value
  const first = days[0].date
  const last = days[6].date
  const monthYear = (date: Date) => date.toLocaleDateString('tr-TR', { month: 'long', year: 'numeric' })
  return monthYear(first) === monthYear(last)
    ? `${first.getDate()} – ${last.getDate()} ${monthYear(last)}`
    : `${first.getDate()} ${monthYear(first)} – ${last.getDate()} ${monthYear(last)}`
})

const selectedDateKey = computed(() => dateKey(selectedDate.value))

const dayInterviews = computed(() =>
  interviews.value
    .filter((item) => item.date === selectedDateKey.value && item.status !== 'İptal')
    .sort((a, b) => a.time.localeCompare(b.time)),
)

const upcoming = computed(() =>
  interviews.value
    .filter((item) => item.status === 'Planlandı' && item.date >= dateKey(today))
    .sort((a, b) => `${a.date} ${a.time}`.localeCompare(`${b.date} ${b.time}`))
    .slice(0, 4),
)

function formatLongDate(date: Date) {
  return date.toLocaleDateString('tr-TR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })
}

function addInterview() {
  const candidate = selectedCandidate.value

  if (!candidate || !form.value.date || !form.value.interviewer.trim()) return

  store.addInterview({
    candidateId: candidate.id,
    candidate: candidate.name,
    initials: candidate.initials,
    position: candidate.position,
    date: form.value.date,
    time: form.value.time,
    duration: form.value.duration,
    type: form.value.type,
    interviewer: form.value.interviewer.trim(),
  })

  selectedDate.value = new Date(`${form.value.date}T12:00:00`)
  weekOffset.value = 0
  form.value = {
    candidateId: null,
    date: '',
    time: '10:00',
    duration: '45 dk',
    type: 'Teknik mülakat',
    interviewer: '',
  }
  showModal.value = false
}

function cancelInterview(id: number) {
  store.cancelInterview(id)
  selectedInterview.value = null
}
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">İŞE ALIM SÜRECİ</div>
        <h1>Mülakat Takvimi</h1>
        <p class="subtitle">Görüşmeleri planlayın, takip edin ve ekibinizin takvimini yönetin.</p>
      </div>
      <button class="button button-primary" @click="showModal = true">＋ Mülakat planla</button>
    </header>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">▦</span>
        <div>
          <small>Toplam mülakat</small><strong>{{ interviews.filter((i) => i.status !== 'İptal').length }}</strong
          ><small>Planlanan görüşmeler</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">◷</span>
        <div>
          <small>Bugünkü görüşmeler</small
          ><strong>{{ interviews.filter((i) => i.date === dateKey(today) && i.status === 'Planlandı').length }}</strong
          ><small>Bugün</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◎</span>
        <div>
          <small>Yaklaşan görüşmeler</small><strong>{{ upcoming.length }}</strong
          ><small>Takip edilecek</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div>
          <small>Tamamlanan</small><strong>{{ interviews.filter((i) => i.status === 'Tamamlandı').length }}</strong
          ><small>Sonuçlandırılan</small>
        </div>
      </article>
    </section>

    <div class="content-grid">
      <section class="panel calendar-panel">
        <div class="panel-heading">
          <div>
            <h2>Haftalık takvim</h2>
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
              Bugün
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
            <i v-if="day.interviews > 0">{{ day.interviews }} görüşme</i>
            <i v-else class="no-meeting">—</i>
          </button>
        </div>

        <div class="day-heading">
          <div>
            <h3>{{ formatLongDate(selectedDate) }}</h3>
            <p>{{ dayInterviews.length }} planlanmış görüşme</p>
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
            ＋ Ekle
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
                ><span>Görüşmeci: {{ item.interviewer }}</span>
              </div>
            </div>
          </article>
        </div>
        <div v-else class="empty-day">
          <span>▦</span>
          <strong>Bu gün için mülakat yok</strong>
          <p>Yeni bir görüşme planlayarak takviminizi doldurun.</p>
          <button
            class="button button-primary"
            @click="
              () => {
                form.date = selectedDateKey
                showModal = true
              }
            "
          >
            Mülakat planla
          </button>
        </div>
      </section>

      <aside class="panel upcoming-panel">
        <div class="panel-heading">
          <div>
            <h2>Yaklaşan mülakatlar</h2>
            <p>Sıradaki görüşmeler</p>
          </div>
          <span class="upcoming-count">{{ upcoming.length }}</span>
        </div>
        <article v-for="item in upcoming" :key="item.id" class="upcoming-item" @click="selectedInterview = item">
          <div class="upcoming-date">
            <strong>{{ new Date(`${item.date}T12:00:00`).getDate() }}</strong>
            <span>{{ new Date(`${item.date}T12:00:00`).toLocaleDateString('tr-TR', { month: 'short' }) }}</span>
          </div>
          <div class="upcoming-info">
            <strong>{{ item.candidate }}</strong>
            <span>{{ item.position }}</span>
            <small>{{ item.time }} · {{ item.duration }}</small>
          </div>
        </article>
        <div v-if="upcoming.length === 0" class="empty-upcoming">Yaklaşan mülakat bulunmuyor.</div>
        <button
          class="all-button"
          @click="
            () => {
              weekOffset = 0
              selectedDate = new Date(today.getFullYear(), today.getMonth(), today.getDate())
            }
          "
        >
          Bu haftaya dön →
        </button>
      </aside>
    </div>

    <div v-if="selectedInterview" class="modal-backdrop" @click.self="selectedInterview = null">
      <section class="modal">
        <button class="modal-close" @click="selectedInterview = null">×</button>
        <div class="eyebrow">MÜLAKAT DETAYI</div>
        <h2>{{ selectedInterview.candidate }}</h2>
        <p class="subtitle">{{ selectedInterview.position }}</p>
        <div class="detail-row">
          <span>Tarih</span><strong>{{ selectedInterview.date }}</strong>
        </div>
        <div class="detail-row">
          <span>Saat</span><strong>{{ selectedInterview.time }}</strong>
        </div>
        <div class="detail-row">
          <span>Süre</span><strong>{{ selectedInterview.duration }}</strong>
        </div>
        <div class="detail-row">
          <span>Görüşme türü</span><strong>{{ selectedInterview.type }}</strong>
        </div>
        <div class="detail-row">
          <span>Görüşmeci</span><strong>{{ selectedInterview.interviewer }}</strong>
        </div>
        <div class="modal-actions">
          <button class="button button-light" @click="selectedInterview = null">Kapat</button>
          <button
            v-if="selectedInterview.status === 'Planlandı'"
            class="button button-danger"
            @click="cancelInterview(selectedInterview.id)"
          >
            Mülakatı iptal et
          </button>
        </div>
      </section>
    </div>

    <div v-if="showModal" class="modal-backdrop" @click.self="showModal = false">
      <form class="modal" @submit.prevent="addInterview">
        <button type="button" class="modal-close" @click="showModal = false">×</button>
        <div class="eyebrow">YENİ GÖRÜŞME</div>
        <h2>Mülakat planla</h2>
        <p class="subtitle">Aday ve görüşme bilgilerini doldurun.</p>
        <label
          >Aday seç
          <select v-model.number="form.candidateId" required>
            <option :value="null" disabled>Aday seçin</option>
            <option v-for="candidate in candidates" :key="candidate.id" :value="candidate.id">
              {{ candidate.name }} — {{ candidate.email }}
            </option>
          </select>
        </label>
        <label
          >Pozisyon
          <input :value="selectedCandidate?.position ?? ''" readonly placeholder="Önce aday seçin" />
        </label>
        <div class="form-row">
          <label>Tarih<input v-model="form.date" type="date" required /></label>
          <label>Saat<input v-model="form.time" type="time" required /></label>
        </div>
        <div class="form-row">
          <label
            >Süre<select v-model="form.duration">
              <option>30 dk</option>
              <option>45 dk</option>
              <option>60 dk</option>
              <option>90 dk</option>
            </select></label
          >
          <label
            >Görüşme türü<select v-model="form.type">
              <option>Teknik mülakat</option>
              <option>İK görüşmesi</option>
              <option>Portfolyo görüşmesi</option>
              <option>Yönetici görüşmesi</option>
            </select></label
          >
        </div>
        <label>Görüşmeci<input v-model="form.interviewer" required placeholder="Görüşmeci adı" /></label>
        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showModal = false">Vazgeç</button
          ><button type="submit" class="button button-primary">Mülakatı kaydet</button>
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
