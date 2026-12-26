<script setup lang="ts">
import { computed, ref } from 'vue'
import { useHireFlowStore, type Department } from '../../stores/hireflow'

type DepartmentView = Department & { openJobs: number }

const store = useHireFlowStore()
const search = ref('')
const showForm = ref(false)
const editingId = ref<number | null>(null)
const selected = ref<DepartmentView | null>(null)

const form = ref({
  name: '',
  description: '',
  manager: '',
  employees: 0,
  openJobs: 0,
})

const departments = computed<DepartmentView[]>(() =>
  store.departments.map((department) => ({
    ...department,
    openJobs: store.jobs.filter((job) => job.department === department.name && job.status === 'Yayında').length,
  })),
)

const filtered = computed(() =>
  departments.value.filter((department) =>
    `${department.name} ${department.manager}`.toLocaleLowerCase('tr').includes(search.value.toLocaleLowerCase('tr')),
  ),
)

const totalEmployees = computed(() => departments.value.reduce((sum, department) => sum + department.employees, 0))

const totalJobs = computed(() => store.jobs.filter((job) => job.status === 'Yayında').length)

const activeDepartments = computed(() => departments.value.filter((department) => department.active).length)

function openCreate() {
  editingId.value = null
  form.value = { name: '', description: '', manager: '', employees: 0, openJobs: 0 }
  showForm.value = true
}

function openEdit(department: DepartmentView) {
  editingId.value = department.id
  form.value = {
    name: department.name,
    description: department.description,
    manager: department.manager,
    employees: department.employees,
    openJobs: department.openJobs,
  }
  showForm.value = true
}

function saveDepartment() {
  if (!form.value.name.trim() || !form.value.manager.trim()) return

  const data = {
    name: form.value.name,
    description: form.value.description,
    manager: form.value.manager,
    employees: form.value.employees,
  }

  const success =
    editingId.value !== null ? store.updateDepartment(editingId.value, data) : store.addDepartment(data) !== null

  if (!success) {
    window.alert('Bu departman adı zaten kullanılıyor.')
    return
  }

  showForm.value = false
}

function toggleStatus(department: DepartmentView) {
  store.toggleDepartment(department.id)
}

function deleteDepartment(department: DepartmentView) {
  if (!window.confirm(`"${department.name}" departmanını silmek istediğine emin misin?`)) return

  if (!store.deleteDepartment(department.id)) {
    window.alert('Bu departmana bağlı ilan veya ekip üyesi var. Önce bu ilişkileri güncelleyin.')
    return
  }

  selected.value = null
}
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">ORGANİZASYON YÖNETİMİ</div>
        <h1>Departmanlar</h1>
        <p class="subtitle">Şirket organizasyonunu ve departman ekiplerini tek yerden yönetin.</p>
      </div>
      <button class="button button-primary" @click="openCreate">＋ Departman ekle</button>
    </header>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">▦</span>
        <div>
          <small>Toplam departman</small><strong>{{ departments.length }}</strong
          ><small>{{ activeDepartments }} aktif departman</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">♙</span>
        <div>
          <small>Toplam çalışan</small><strong>{{ totalEmployees }}</strong
          ><small>Tüm departmanlar</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">▤</span>
        <div>
          <small>Açık pozisyon</small><strong>{{ totalJobs }}</strong
          ><small>İşe alım devam ediyor</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div>
          <small>Aktif departman</small><strong>{{ activeDepartments }}</strong
          ><small>Organizasyon durumu</small>
        </div>
      </article>
    </section>

    <section class="content-panel">
      <div class="panel-heading">
        <div>
          <h2>Departman listesi</h2>
          <p>Departman bilgilerini görüntüleyin ve yönetin.</p>
        </div>
        <div class="search-box">
          <span>⌕</span><input v-model="search" placeholder="Departman veya yönetici ara..." />
        </div>
      </div>

      <div class="department-grid">
        <article v-for="department in filtered" :key="department.id" class="department-card">
          <div class="card-top">
            <div class="department-symbol" :style="{ background: department.color + '18', color: department.color }">
              ▦
            </div>
            <button class="more" @click="selected = department">•••</button>
          </div>

          <div class="department-title">
            <h3>{{ department.name }}</h3>
            <span class="status" :class="department.active ? 'active' : 'inactive'">{{
              department.active ? 'Aktif' : 'Pasif'
            }}</span>
          </div>
          <p class="description">{{ department.description }}</p>

          <div class="manager">
            <span class="avatar" :style="{ background: department.color + '20', color: department.color }">{{
              department.initials
            }}</span>
            <div>
              <small>Departman yöneticisi</small><strong>{{ department.manager }}</strong>
            </div>
          </div>

          <div class="card-metrics">
            <div>
              <strong>{{ department.employees }}</strong
              ><small>Çalışan</small>
            </div>
            <div>
              <strong>{{ department.openJobs }}</strong
              ><small>Açık pozisyon</small>
            </div>
          </div>

          <div class="card-actions">
            <button class="button button-light" @click="openEdit(department)">Düzenle</button>
            <button class="button button-outline" @click="toggleStatus(department)">
              {{ department.active ? 'Pasifleştir' : 'Aktifleştir' }}
            </button>
          </div>
        </article>

        <button class="add-card" @click="openCreate">
          <span>＋</span>
          <strong>Yeni departman oluştur</strong>
          <small>Organizasyonunuza yeni bir ekip ekleyin.</small>
        </button>
      </div>

      <div v-if="filtered.length === 0" class="empty">Aramanızla eşleşen departman bulunamadı.</div>
    </section>

    <div v-if="showForm" class="modal-backdrop" @click.self="showForm = false">
      <form class="modal" @submit.prevent="saveDepartment">
        <button type="button" class="modal-close" @click="showForm = false">×</button>
        <div class="eyebrow">ORGANİZASYON</div>
        <h2>{{ editingId ? 'Departmanı düzenle' : 'Yeni departman' }}</h2>
        <p class="subtitle">Departman bilgilerini girin.</p>

        <label>Departman adı<input v-model="form.name" required placeholder="Örn. Yazılım Geliştirme" /></label>
        <label
          >Açıklama<textarea v-model="form.description" rows="3" placeholder="Departmanın görev ve sorumlulukları..." />
        </label>
        <label>Departman yöneticisi<input v-model="form.manager" required placeholder="Ad Soyad" /></label>
        <div class="form-row">
          <label>Çalışan sayısı<input v-model.number="form.employees" type="number" min="0" /></label>
          <label>Açık pozisyon<input v-model.number="form.openJobs" type="number" min="0" /></label>
        </div>

        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showForm = false">Vazgeç</button>
          <button type="submit" class="button button-primary">Kaydet</button>
        </div>
      </form>
    </div>

    <div v-if="selected" class="modal-backdrop" @click.self="selected = null">
      <section class="modal detail-modal">
        <button class="modal-close" @click="selected = null">×</button>
        <div class="eyebrow">DEPARTMAN DETAYI</div>
        <div class="detail-heading">
          <span class="department-symbol large" :style="{ background: selected.color + '18', color: selected.color }"
            >▦</span
          >
          <div>
            <h2>{{ selected.name }}</h2>
            <span class="status" :class="selected.active ? 'active' : 'inactive'">{{
              selected.active ? 'Aktif' : 'Pasif'
            }}</span>
          </div>
        </div>
        <p class="description detail-description">{{ selected.description }}</p>
        <div class="detail-metrics">
          <div>
            <strong>{{ selected.employees }}</strong
            ><small>Çalışan</small>
          </div>
          <div>
            <strong>{{ selected.openJobs }}</strong
            ><small>Açık pozisyon</small>
          </div>
        </div>
        <div class="manager detail-manager">
          <span class="avatar">{{ selected.initials }}</span>
          <div>
            <small>Departman yöneticisi</small><strong>{{ selected.manager }}</strong>
          </div>
        </div>
        <div class="modal-actions">
          <button class="button button-danger" @click="deleteDepartment(selected!)">Departmanı sil</button>
          <button
            class="button button-primary"
            @click="
              () => {
                openEdit(selected!)
                selected = null
              }
            "
          >
            Düzenle
          </button>
        </div>
      </section>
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
  padding: 10px 13px;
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
.button-outline {
  border: 1px solid var(--va-background-border);
  background: transparent;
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
.content-panel,
.department-card {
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
.content-panel {
  padding: 22px;
}
.panel-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
  margin-bottom: 22px;
}
.panel-heading h2 {
  font-size: 16px;
  margin: 0 0 5px;
}
.search-box {
  display: flex;
  align-items: center;
  gap: 9px;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 12px;
  color: var(--va-text-secondary);
  width: min(330px, 100%);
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
.department-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}
.department-card {
  padding: 18px;
  min-width: 0;
}
.card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 17px;
}
.department-symbol {
  width: 42px;
  height: 42px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  font-size: 20px;
}
.department-symbol.large {
  width: 52px;
  height: 52px;
  font-size: 24px;
}
.more {
  border: 0;
  background: transparent;
  color: var(--va-text-secondary);
  cursor: pointer;
}
.department-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.department-title h3 {
  font-size: 14px;
  margin: 0;
  font-weight: 750;
}
.status {
  font-size: 9px;
  padding: 5px 8px;
  border-radius: 20px;
  font-weight: 750;
  white-space: nowrap;
}
.status.active {
  background: #e5f8ee;
  color: #26945c;
}
.status.inactive {
  background: #ffe9e9;
  color: #d45c5c;
}
.description {
  font-size: 11px;
  color: var(--va-text-secondary);
  line-height: 1.6;
  min-height: 36px;
  margin: 10px 0 16px;
}
.manager {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 13px 0;
  border-top: 1px solid var(--va-background-border);
}
.avatar {
  width: 34px;
  height: 34px;
  flex: none;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: #eeeaff;
  color: #7668e8;
  font-size: 10px;
  font-weight: 750;
}
.manager div {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.manager small,
.card-metrics small,
.detail-metrics small {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.manager strong {
  font-size: 11px;
}
.card-metrics,
.detail-metrics {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 13px 0;
  border-top: 1px solid var(--va-background-border);
}
.card-metrics div,
.detail-metrics div {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.card-metrics strong {
  font-size: 19px;
}
.card-actions {
  display: flex;
  gap: 8px;
  border-top: 1px solid var(--va-background-border);
  padding-top: 13px;
}
.card-actions button {
  flex: 1;
}
.add-card {
  border: 1px dashed var(--va-background-border);
  border-radius: 12px;
  background: var(--va-background-secondary);
  color: var(--va-text-primary);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 280px;
  cursor: pointer;
  padding: 20px;
}
.add-card > span {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: #eeeaff;
  color: #7668e8;
  font-size: 25px;
}
.add-card strong {
  font-size: 13px;
}
.add-card small {
  font-size: 11px;
  color: var(--va-text-secondary);
  text-align: center;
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
  font-size: 11px;
  font-weight: 650;
  margin-top: 15px;
}
.modal input,
.modal textarea {
  width: 100%;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 10px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font: inherit;
  font-weight: 400;
}
.modal input {
  height: 40px;
}
.modal textarea {
  resize: vertical;
}
.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 24px;
}
.detail-heading {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 18px;
}
.detail-heading h2 {
  margin-bottom: 8px;
}
.detail-description {
  margin: 17px 0;
}
.detail-metrics {
  background: var(--va-background-secondary);
  border-radius: 9px;
  padding: 16px;
}
.detail-metrics strong {
  font-size: 23px;
}
.detail-manager {
  margin-top: 12px;
}
@media (max-width: 1000px) {
  .department-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
@media (max-width: 850px) {
  .stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
@media (max-width: 600px) {
  .page-header,
  .panel-heading {
    align-items: flex-start;
    flex-direction: column;
  }
  .search-box {
    width: 100%;
  }
  .department-grid {
    grid-template-columns: 1fr;
  }
  .content-panel {
    padding: 14px;
  }
}
</style>
