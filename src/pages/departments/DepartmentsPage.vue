<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { api, type Department, type Job, type TeamMember } from '../../services/hireflow'

const { t, locale } = useI18n()

type DepartmentView = {
  id: number
  name: string
  originalName: string
  description: string
  originalDescription: string
  active: boolean
  color: string
  initials: string
  manager: string
  employees: number
  openJobs: number
}

const localizedDepartmentContent: Record<string, { name: string; description: string }> = {
  'Yazılım Geliştirme': {
    name: 'Software Development',
    description: 'Frontend, backend, and software architecture teams.',
  },
  'Ürün ve Tasarım': {
    name: 'Product & Design',
    description: 'Product management, UX, and UI design teams.',
  },
  'İnsan Kaynakları': {
    name: 'Human Resources',
    description: 'Recruitment and employee experience team.',
  },
  Pazarlama: {
    name: 'Marketing',
    description: 'Digital marketing and brand communications team.',
  },
}

const colors = ['#7367f0', '#28c76f', '#00cfe8', '#ff9f43', '#ea5455', '#8b83d8']

const search = ref('')
const showForm = ref(false)
const editingId = ref<number | null>(null)
const selected = ref<DepartmentView | null>(null)
const loading = ref(false)
const errorMessage = ref('')

const departmentsData = ref<Department[]>([])
const jobs = ref<Job[]>([])
const teamMembers = ref<TeamMember[]>([])

const form = ref({
  name: '',
  description: '',
})

const departments = computed<DepartmentView[]>(() =>
  departmentsData.value.map((department, index) => {
    const translation = locale.value === 'gb' ? localizedDepartmentContent[department.name] : undefined
    const displayName = translation?.name ?? department.name
    const originalDescription = department.description ?? ''
    const displayDescription = originalDescription
      ? (translation?.description ?? originalDescription)
      : t('departmentPage.noDescription')

    const members = teamMembers.value.filter((member) => member.department_id === department.id)
    const openJobs = jobs.value.filter(
      (job) => job.department_id === department.id && job.status === 'published',
    ).length

    return {
      id: department.id,
      name: displayName,
      originalName: department.name,
      description: displayDescription,
      originalDescription,
      active: department.is_active,
      color: colors[index % colors.length],
      initials: displayName
        .split(/\s+/)
        .slice(0, 2)
        .map((part) => part.charAt(0))
        .join('')
        .toLocaleUpperCase(locale.value === 'gb' ? 'en' : 'tr'),
      manager: t('departmentPage.unassigned'),
      employees: members.length,
      openJobs,
    }
  }),
)

const filtered = computed(() =>
  departments.value.filter((department) =>
    department.name
      .toLocaleLowerCase(locale.value === 'gb' ? 'en' : 'tr')
      .includes(search.value.toLocaleLowerCase(locale.value === 'gb' ? 'en' : 'tr')),
  ),
)

const totalEmployees = computed(() => teamMembers.value.filter((member) => member.department_id !== null).length)

const totalJobs = computed(() => jobs.value.filter((job) => job.status === 'published').length)

const activeDepartments = computed(() => departments.value.filter((department) => department.active).length)

async function loadData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [departmentData, jobData, teamData] = await Promise.all([api.departments(), api.jobs(), api.team()])

    departmentsData.value = departmentData
    jobs.value = jobData
    teamMembers.value = teamData

    if (selected.value) {
      selected.value = departments.value.find((department) => department.id === selected.value?.id) ?? null
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('departmentPage.loadError')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  form.value = { name: '', description: '' }
  errorMessage.value = ''
  showForm.value = true
}

function openEdit(department: DepartmentView) {
  editingId.value = department.id
  form.value = {
    name: department.originalName,
    description: department.originalDescription,
  }
  errorMessage.value = ''
  showForm.value = true
}

async function saveDepartment() {
  const name = form.value.name.trim()

  if (name.length < 2) {
    errorMessage.value = t('departmentPage.nameValidation')
    return
  }

  loading.value = true
  errorMessage.value = ''

  try {
    const data = {
      name,
      description: form.value.description.trim() || undefined,
    }

    if (editingId.value !== null) {
      await api.updateDepartment(editingId.value, data)
    } else {
      await api.createDepartment(data)
    }

    showForm.value = false
    await loadData()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('departmentPage.saveError')
  } finally {
    loading.value = false
  }
}

async function toggleStatus(department: DepartmentView) {
  errorMessage.value = ''

  try {
    await api.updateDepartment(department.id, {
      is_active: !department.active,
    })
    await loadData()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('departmentPage.statusError')
  }
}

async function deleteDepartment(department: DepartmentView) {
  if (!window.confirm(`"${department.name}" ${t('departmentPage.deleteConfirm')}`)) {
    return
  }

  errorMessage.value = ''

  try {
    await api.deleteDepartment(department.id)
    selected.value = null
    await loadData()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('departmentPage.deleteError')
  }
}

onMounted(loadData)
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">{{ t('departmentPage.eyebrow') }}</div>
        <h1>{{ t('departmentPage.title') }}</h1>
        <p class="subtitle">{{ t('departmentPage.subtitle') }}</p>
      </div>
      <button class="button button-primary" @click="openCreate">＋ {{ t('departmentPage.addDepartment') }}</button>
    </header>

    <p v-if="errorMessage" class="page-error">{{ errorMessage }}</p>
    <p v-if="loading" class="description">{{ t('departmentPage.loading') }}</p>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">▦</span>
        <div>
          <small>{{ t('departmentPage.totalDepartments') }}</small>
          <strong>{{ departments.length }}</strong>
          <small>{{ activeDepartments }} {{ t('departmentPage.activeDepartments') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">♙</span>
        <div>
          <small>{{ t('departmentPage.totalEmployees') }}</small>
          <strong>{{ totalEmployees }}</strong>
          <small>{{ t('departmentPage.assignedMembers') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">▤</span>
        <div>
          <small>{{ t('departmentPage.openPositions') }}</small>
          <strong>{{ totalJobs }}</strong>
          <small>{{ t('departmentPage.publishedJobs') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div>
          <small>{{ t('departmentPage.activeDepartment') }}</small>
          <strong>{{ activeDepartments }}</strong>
          <small>{{ t('departmentPage.organizationStatus') }}</small>
        </div>
      </article>
    </section>

    <section class="content-panel">
      <div class="panel-heading">
        <div>
          <h2>{{ t('departmentPage.departmentList') }}</h2>
          <p>{{ t('departmentPage.listDescription') }}</p>
        </div>
        <div class="search-box">
          <span>⌕</span>
          <input v-model="search" :placeholder="t('departmentPage.searchPlaceholder')" />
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
            <span class="status" :class="department.active ? 'active' : 'inactive'">
              {{ department.active ? t('departmentPage.active') : t('departmentPage.inactive') }}
            </span>
          </div>

          <p class="description">{{ department.description }}</p>

          <div class="manager">
            <span class="avatar" :style="{ background: department.color + '20', color: department.color }">
              {{ department.initials }}
            </span>
            <div>
              <small>{{ t('departmentPage.departmentTeam') }}</small>
              <strong>{{ department.name }}</strong>
            </div>
          </div>

          <div class="card-metrics">
            <div>
              <strong>{{ department.employees }}</strong>
              <small>{{ t('departmentPage.employees') }}</small>
            </div>
            <div>
              <strong>{{ department.openJobs }}</strong>
              <small>{{ t('departmentPage.openPositions') }}</small>
            </div>
          </div>

          <div class="card-actions">
            <button class="button button-light" @click="openEdit(department)">{{ t('departmentPage.edit') }}</button>
            <button class="button button-outline" @click="toggleStatus(department)">
              {{ department.active ? t('departmentPage.deactivate') : t('departmentPage.activate') }}
            </button>
          </div>
        </article>

        <button class="add-card" @click="openCreate">
          <span>＋</span>
          <strong>{{ t('departmentPage.createNew') }}</strong>
          <small>{{ t('departmentPage.createDescription') }}</small>
        </button>
      </div>

      <div v-if="!loading && filtered.length === 0" class="empty">{{ t('departmentPage.emptySearch') }}</div>
    </section>

    <!-- Departman oluşturma / düzenleme -->
    <div v-if="showForm" class="modal-backdrop" @click.self="showForm = false">
      <form class="modal" @submit.prevent="saveDepartment">
        <button type="button" class="modal-close" @click="showForm = false">×</button>
        <div class="eyebrow">{{ t('departmentPage.organization') }}</div>
        <h2>{{ editingId ? t('departmentPage.editDepartment') : t('departmentPage.newDepartment') }}</h2>
        <p class="subtitle">{{ t('departmentPage.formDescription') }}</p>

        <label>
          {{ t('departmentPage.departmentName') }}
          <input v-model="form.name" required :placeholder="t('departmentPage.namePlaceholder')" />
        </label>

        <label>
          {{ t('departmentPage.description') }}
          <textarea v-model="form.description" rows="3" :placeholder="t('departmentPage.descriptionPlaceholder')" />
        </label>

        <p class="description">
          {{ t('departmentPage.employees') }} sayısı ve açık pozisyonlar kayıtlar üzerinden otomatik hesaplanır.
        </p>

        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showForm = false">
            {{ t('departmentPage.cancel') }}
          </button>
          <button type="submit" class="button button-primary" :disabled="loading">
            {{ loading ? t('departmentPage.saving') : t('departmentPage.save') }}
          </button>
        </div>
      </form>
    </div>

    <!-- Departman detayları -->
    <div v-if="selected" class="modal-backdrop" @click.self="selected = null">
      <section class="modal">
        <button type="button" class="modal-close" @click="selected = null">×</button>
        <div class="eyebrow">{{ t('departmentPage.detailTitle') }}</div>
        <h2>{{ selected.name }}</h2>
        <span class="status" :class="selected.active ? 'active' : 'inactive'">
          {{ selected.active ? t('departmentPage.active') : t('departmentPage.inactive') }}
        </span>

        <p class="description detail-description">{{ selected.description }}</p>

        <div class="detail-metrics">
          <div>
            <strong>{{ selected.employees }}</strong>
            <small>{{ t('departmentPage.employees') }}</small>
          </div>
          <div>
            <strong>{{ selected.openJobs }}</strong>
            <small>{{ t('departmentPage.openPositions') }}</small>
          </div>
        </div>

        <div class="modal-actions">
          <button type="button" class="button button-danger" @click="deleteDepartment(selected!)">
            {{ t('departmentPage.deleteDepartment') }}
          </button>
          <button
            type="button"
            class="button button-primary"
            @click="
              () => {
                openEdit(selected!)
                selected = null
              }
            "
          >
            {{ t('departmentPage.edit') }}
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
