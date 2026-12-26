<script setup lang="ts">
import { computed, ref } from 'vue'
import { useHireFlowStore, type HireFlowEvaluation } from '../../stores/hireflow'

const store = useHireFlowStore()
type Evaluation = HireFlowEvaluation

const evaluations = computed(() => store.evaluations)
const candidates = computed(() => store.candidates)

const search = ref('')
const filter = ref('Tümü')
const selected = ref<Evaluation | null>(null)
const showForm = ref(false)

const form = ref({
  candidateId: null as number | null,
  interviewer: '',
  technical: 3,
  communication: 3,
  problemSolving: 3,
  culture: 3,
  recommendation: 'Değerlendirme bekliyor',
  strengths: '',
  improvements: '',
  notes: '',
})

const selectedCandidate = computed(
  () => candidates.value.find((candidate) => candidate.id === form.value.candidateId) ?? null,
)

const average = (item: Evaluation) =>
  Math.round((item.technical + item.communication + item.problemSolving + item.culture) / 4)

const filtered = computed(() =>
  evaluations.value.filter((item) => {
    const matchesSearch = `${item.name} ${item.position} ${item.interviewer}`
      .toLocaleLowerCase('tr')
      .includes(search.value.toLocaleLowerCase('tr'))

    const matchesFilter =
      filter.value === 'Tümü' ||
      (filter.value === 'Olumlu' &&
        (item.recommendation === 'Olumlu' || item.recommendation === 'Kesinlikle olumlu')) ||
      item.recommendation === filter.value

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

const pendingCount = computed(
  () =>
    evaluations.value.filter(
      (item) => item.recommendation === 'Değerlendirme bekliyor' || item.recommendation === 'Kararsız',
    ).length,
)

function scoreClass(score: number) {
  if (score >= 85) return 'excellent'
  if (score >= 70) return 'good'
  if (score >= 50) return 'average'
  return 'low'
}

function resetForm() {
  form.value = {
    candidateId: null,
    interviewer: '',
    technical: 3,
    communication: 3,
    problemSolving: 3,
    culture: 3,
    recommendation: 'Değerlendirme bekliyor',
    strengths: '',
    improvements: '',
    notes: '',
  }
}

function createEvaluation() {
  if (!form.value.candidateId || !form.value.interviewer.trim()) return

  store.addEvaluation({
    candidateId: form.value.candidateId,
    interviewer: form.value.interviewer.trim(),
    technical: form.value.technical * 20,
    communication: form.value.communication * 20,
    problemSolving: form.value.problemSolving * 20,
    culture: form.value.culture * 20,
    recommendation: form.value.recommendation,
    strengths: form.value.strengths,
    improvements: form.value.improvements,
    notes: form.value.notes,
  })

  selected.value = evaluations.value[0] ?? null
  showForm.value = false
  resetForm()
}
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">ADAY ANALİZİ</div>
        <h1>Aday Değerlendirmeleri</h1>
        <p class="subtitle">Aday performanslarını ölçün ve veriye dayalı işe alım kararları alın.</p>
      </div>
      <button class="button button-primary" @click="showForm = true">＋ Değerlendirme ekle</button>
    </header>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">◎</span>
        <div>
          <small>Toplam değerlendirme</small><strong>{{ evaluations.length }}</strong
          ><small>Tüm adaylar</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">★</span>
        <div>
          <small>Ortalama puan</small><strong>{{ averageScore }}/100</strong><small>Genel performans</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">✓</span>
        <div>
          <small>Olumlu değerlendirme</small><strong>{{ positiveCount }}</strong
          ><small
            >{{ evaluations.length ? Math.round((positiveCount / evaluations.length) * 100) : 0 }}% olumlu oran</small
          >
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◷</span>
        <div>
          <small>Karar bekleyen</small><strong>{{ pendingCount }}</strong
          ><small>Takip edilmeli</small>
        </div>
      </article>
    </section>

    <section class="panel">
      <div class="panel-heading">
        <div>
          <h2>Değerlendirme kayıtları</h2>
          <p>{{ filtered.length }} kayıt listeleniyor</p>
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
          Filtreleri temizle
        </button>
      </div>

      <div class="toolbar">
        <div class="search-box">
          <span>⌕</span><input v-model="search" placeholder="Aday, pozisyon veya değerlendirici ara..." />
        </div>
        <select v-model="filter" class="filter-select">
          <option>Tümü</option>
          <option>Olumlu</option>
          <option>Kesinlikle olumlu</option>
          <option>Kararsız</option>
          <option>Olumsuz</option>
          <option>Değerlendirme bekliyor</option>
        </select>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ADAY</th>
              <th>POZİSYON</th>
              <th>PUAN</th>
              <th>DEĞERLENDİREN</th>
              <th>TARİH</th>
              <th>KARAR</th>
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
                  >{{ item.recommendation }}</span
                >
              </td>
              <td><button class="more" @click.stop="selected = item">•••</button></td>
            </tr>
            <tr v-if="filtered.length === 0">
              <td colspan="7" class="empty">Eşleşen değerlendirme bulunamadı.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <div v-if="selected" class="modal-backdrop" @click.self="selected = null">
      <section class="modal detail-modal">
        <button class="modal-close" @click="selected = null">×</button>
        <div class="eyebrow">ADAY DEĞERLENDİRME RAPORU</div>
        <h2>{{ selected.name }}</h2>
        <p class="subtitle">{{ selected.position }} · {{ selected.date }}</p>

        <div class="overall-score">
          <strong :class="scoreClass(average(selected))">{{ average(selected) }}</strong>
          <div><b>Genel değerlendirme puanı</b><span>100 üzerinden</span></div>
        </div>

        <h3>Yetkinlik puanları</h3>
        <div
          v-for="criterion in [
            { label: 'Teknik bilgi', score: selected.technical },
            { label: 'İletişim', score: selected.communication },
            { label: 'Problem çözme', score: selected.problemSolving },
            { label: 'Kültürel uyum', score: selected.culture },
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
          <h3>Güçlü yönler</h3>
          <p>{{ selected.strengths || 'Henüz not eklenmemiş.' }}</p>
        </div>
        <div class="detail-block">
          <h3>Gelişim alanları</h3>
          <p>{{ selected.improvements || 'Henüz not eklenmemiş.' }}</p>
        </div>
        <div class="detail-block">
          <h3>Değerlendirme notu</h3>
          <p>{{ selected.notes || 'Henüz not eklenmemiş.' }}</p>
        </div>
        <div class="detail-row">
          <span>Değerlendiren</span><strong>{{ selected.interviewer }}</strong>
        </div>
        <div class="detail-row">
          <span>İşe alım önerisi</span><strong>{{ selected.recommendation }}</strong>
        </div>
        <button class="button button-primary full" @click="selected = null">Kapat</button>
      </section>
    </div>

    <div v-if="showForm" class="modal-backdrop" @click.self="showForm = false">
      <form class="modal form-modal" @submit.prevent="createEvaluation">
        <button type="button" class="modal-close" @click="showForm = false">×</button>
        <div class="eyebrow">YENİ DEĞERLENDİRME</div>
        <h2>Adayı değerlendir</h2>
        <p class="subtitle">Her yetkinliği 1 ile 5 arasında puanlayın.</p>

        <label
          >Aday seçin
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

        <label>Değerlendiren kişi<input v-model="form.interviewer" required placeholder="Ad Soyad" /></label>

        <div class="rating-section">
          <h3>Yetkinlik puanları</h3>
          <label
            v-for="criterion in [
              { key: 'technical', label: 'Teknik bilgi' },
              { key: 'communication', label: 'İletişim' },
              { key: 'problemSolving', label: 'Problem çözme' },
              { key: 'culture', label: 'Kültürel uyum' },
            ]"
            :key="criterion.key"
            class="rating-row"
          >
            <span>{{ criterion.label }}</span>
            <select v-model.number="form[criterion.key as keyof typeof form]">
              <option :value="1">1 - Zayıf</option>
              <option :value="2">2 - Gelişmeli</option>
              <option :value="3">3 - Orta</option>
              <option :value="4">4 - İyi</option>
              <option :value="5">5 - Çok iyi</option>
            </select>
          </label>
        </div>

        <label
          >Güçlü yönler<textarea v-model="form.strengths" rows="2" placeholder="Adayın güçlü olduğu alanlar..." />
        </label>
        <label
          >Gelişim alanları<textarea
            v-model="form.improvements"
            rows="2"
            placeholder="Geliştirmesi gereken konular..."
          />
        </label>
        <label>Değerlendirme notu<textarea v-model="form.notes" rows="3" placeholder="Görüşme notları..." /></label>
        <label
          >İşe alım önerisi<select v-model="form.recommendation">
            <option>Değerlendirme bekliyor</option>
            <option>Kesinlikle olumlu</option>
            <option>Olumlu</option>
            <option>Kararsız</option>
            <option>Olumsuz</option>
          </select></label
        >

        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showForm = false">Vazgeç</button
          ><button type="submit" class="button button-primary">Değerlendirmeyi kaydet</button>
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
