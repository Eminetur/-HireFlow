<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { api, type Department, type TeamMember } from '../../services/hireflow'

const { t, locale } = useI18n()

interface TeamMemberView {
  id: number
  name: string
  email: string
  role: string
  roleLabel: string
  department: string
  department_id: number | null
  active: boolean
  initials: string
  lastActive: string
}

const search = ref('')
const roleFilter = ref('all')
const statusFilter = ref('all')
const showForm = ref(false)
const selected = ref<TeamMemberView | null>(null)
const editingId = ref<number | null>(null)
const loading = ref(false)
const saving = ref(false)
const errorMessage = ref('')
const teamMembers = ref<TeamMember[]>([])
const departmentRecords = ref<Department[]>([])

const form = ref({
  name: '',
  email: '',
  password: '',
  role: 'recruiter',
  department_id: null as number | null,
})

const roleOptions = computed(() => [
  { label: t('teamPage.roles.admin'), value: 'admin' },
  { label: t('teamPage.roles.recruiter'), value: 'recruiter' },
  { label: t('teamPage.roles.hiringManager'), value: 'hiring_manager' },
  { label: t('teamPage.roles.viewer'), value: 'viewer' },
])

const roleLabel = (role: string) => roleOptions.value.find((item) => item.value === role)?.label ?? role

const initialsOf = (name: string) =>
  name
    .trim()
    .split(/\s+/)
    .map((part) => part[0] ?? '')
    .slice(0, 2)
    .join('')
    .toLocaleUpperCase('tr-TR')

const formatDate = (value: string) =>
  new Intl.DateTimeFormat(locale.value === 'gb' ? 'en-GB' : 'tr-TR', { dateStyle: 'medium' }).format(new Date(value))

function toView(member: TeamMember): TeamMemberView {
  const department = departmentRecords.value.find((item) => item.id === member.department_id)

  return {
    id: member.id,
    name: member.full_name,
    email: member.email,
    role: member.role,
    roleLabel: roleLabel(member.role),
    department: department?.name ?? t('teamPage.unassigned'),
    department_id: member.department_id,
    active: member.is_active,
    initials: initialsOf(member.full_name),
    lastActive: formatDate(member.created_at),
  }
}

const members = computed(() => teamMembers.value.map(toView))
const departments = computed(() => departmentRecords.value.filter((item) => item.is_active))

const filteredMembers = computed(() =>
  members.value.filter((member) => {
    const query = search.value.toLocaleLowerCase('tr-TR')
    const matchesSearch = `${member.name} ${member.email} ${member.department}`
      .toLocaleLowerCase('tr-TR')
      .includes(query)

    const matchesRole = roleFilter.value === 'all' || member.role === roleFilter.value

    const matchesStatus =
      statusFilter.value === 'all' ||
      (statusFilter.value === 'active' && member.active) ||
      (statusFilter.value === 'inactive' && !member.active)

    return matchesSearch && matchesRole && matchesStatus
  }),
)

const activeCount = computed(() => members.value.filter((member) => member.active).length)
const inactiveCount = computed(() => members.value.filter((member) => !member.active).length)
const recruiterCount = computed(() => members.value.filter((member) => member.role === 'recruiter').length)

async function loadData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [teamData, departmentData] = await Promise.all([api.team(), api.departments()])

    teamMembers.value = teamData
    departmentRecords.value = departmentData

    if (selected.value) {
      selected.value = members.value.find((item) => item.id === selected.value?.id) ?? null
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('teamPage.errors.load')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  form.value = {
    name: '',
    email: '',
    password: '',
    role: 'recruiter',
    department_id: departments.value[0]?.id ?? null,
  }
  errorMessage.value = ''
  showForm.value = true
}

function openEdit(member: TeamMemberView) {
  editingId.value = member.id
  form.value = {
    name: member.name,
    email: member.email,
    password: '',
    role: member.role,
    department_id: member.department_id,
  }
  errorMessage.value = ''
  showForm.value = true
}

function editSelected() {
  const member = selected.value
  if (!member) return

  openEdit(member)
  selected.value = null
}

async function saveMember() {
  if (!form.value.name.trim() || !form.value.email.trim()) return

  if (editingId.value === null && form.value.password.length < 8) {
    errorMessage.value = t('teamPage.errors.password')
    return
  }

  saving.value = true
  errorMessage.value = ''

  try {
    if (editingId.value !== null) {
      await api.updateTeamMember(editingId.value, {
        full_name: form.value.name.trim(),
        role: form.value.role,
        department_id: form.value.department_id,
      })
    } else {
      await api.createTeamMember({
        full_name: form.value.name.trim(),
        email: form.value.email.trim(),
        password: form.value.password,
        role: form.value.role,
        department_id: form.value.department_id ?? undefined,
      })
    }

    showForm.value = false
    await loadData()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('teamPage.errors.save')
  } finally {
    saving.value = false
  }
}

async function toggleStatus(member: TeamMemberView) {
  errorMessage.value = ''

  try {
    await api.updateTeamMember(member.id, {
      is_active: !member.active,
    })

    selected.value = null
    await loadData()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t('teamPage.errors.status')
  }
}

function roleClass(role: string) {
  if (role === 'admin') return 'admin'
  if (role === 'recruiter') return 'recruiter'
  if (role === 'hiring_manager') return 'interviewer'
  return 'viewer'
}

onMounted(loadData)

function clearFilters() {
  search.value = ''
  roleFilter.value = 'all'
  statusFilter.value = 'all'
}
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">{{ t('teamPage.eyebrow') }}</div>
        <h1>{{ t('teamPage.title') }}</h1>
        <p class="subtitle">{{ t('teamPage.subtitle') }}</p>
      </div>
      <button class="button button-primary" @click="openCreate">＋ {{ t('teamPage.invite') }}</button>
    </header>

    <p v-if="errorMessage" class="page-error">{{ errorMessage }}</p>
    <p v-if="loading" class="subtitle">{{ t('teamPage.loading') }}</p>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">♙</span>
        <div>
          <small>{{ t('teamPage.stats.total') }}</small
          ><strong>{{ members.length }}</strong
          ><small>{{ t('teamPage.stats.allMembers') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div>
          <small>{{ t('teamPage.stats.active') }}</small
          ><strong>{{ activeCount }}</strong
          ><small>{{ t('teamPage.stats.canAccess') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">◎</span>
        <div>
          <small>{{ t('teamPage.stats.recruiters') }}</small
          ><strong>{{ recruiterCount }}</strong
          ><small>{{ t('teamPage.stats.recruitmentTeam') }}</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◷</span>
        <div>
          <small>{{ t('teamPage.stats.inactive') }}</small
          ><strong>{{ inactiveCount }}</strong
          ><small>{{ t('teamPage.stats.noAccess') }}</small>
        </div>
      </article>
    </section>

    <section class="panel">
      <div class="panel-heading">
        <div>
          <h2>{{ t('teamPage.members') }}</h2>
          <p>{{ filteredMembers.length }} {{ t('teamPage.usersListed') }}</p>
        </div>
        <button class="button button-light" @click="clearFilters">{{ t('teamPage.clearFilters') }}</button>
      </div>

      <div class="toolbar">
        <div class="search-box">
          <span>⌕</span>
          <input v-model="search" :placeholder="t('teamPage.searchPlaceholder')" />
        </div>
        <select v-model="roleFilter">
          <option value="all">{{ t('teamPage.filters.all') }}</option>
          <option v-for="role in roleOptions" :key="role.value" :value="role.value">{{ role.label }}</option>
        </select>
        <select v-model="statusFilter">
          <option value="all">{{ t('teamPage.filters.all') }}</option>
          <option value="active">{{ t('teamPage.filters.active') }}</option>
          <option value="inactive">{{ t('teamPage.filters.inactive') }}</option>
        </select>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>{{ t('teamPage.table.user') }}</th>
              <th>{{ t('teamPage.table.role') }}</th>
              <th>{{ t('teamPage.table.department') }}</th>
              <th>{{ t('teamPage.table.createdAt') }}</th>
              <th>{{ t('teamPage.table.status') }}</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="member in filteredMembers" :key="member.id" @click="selected = member">
              <td>
                <div class="person">
                  <span class="avatar">{{ member.initials }}</span>
                  <div>
                    <strong>{{ member.name }}</strong>
                    <small>{{ member.email }}</small>
                  </div>
                </div>
              </td>
              <td>
                <span class="role" :class="roleClass(member.role)">{{ member.roleLabel }}</span>
              </td>
              <td>{{ member.department }}</td>
              <td>{{ member.lastActive }}</td>
              <td>
                <span class="status" :class="member.active ? 'active' : 'inactive'">
                  {{ member.active ? t('teamPage.filters.active') : t('teamPage.filters.inactive') }}
                </span>
              </td>
              <td><button class="more" @click.stop="selected = member">•••</button></td>
            </tr>
            <tr v-if="filteredMembers.length === 0">
              <td colspan="6" class="empty">
                {{ loading ? t('teamPage.loading') : t('teamPage.empty') }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="permissions-panel">
      <div class="permissions-heading">
        <div>
          <h2>{{ t('teamPage.permissions.title') }}</h2>
          <p>{{ t('teamPage.permissions.subtitle') }}</p>
        </div>
      </div>
      <div class="permission-grid">
        <article class="permission-card">
          <span class="role-icon admin-icon">♛</span>
          <h3>{{ t('teamPage.roles.admin') }}</h3>
          <p>{{ t('teamPage.permissions.adminDescription') }}</p>
          <span class="permission-label">{{ t('teamPage.permissions.fullAccess') }}</span>
        </article>
        <article class="permission-card">
          <span class="role-icon recruiter-icon">◎</span>
          <h3>{{ t('teamPage.roles.recruiter') }}</h3>
          <p>{{ t('teamPage.permissions.recruiterDescription') }}</p>
          <span class="permission-label">{{ t('teamPage.permissions.recruitmentManagement') }}</span>
        </article>
        <article class="permission-card">
          <span class="role-icon interviewer-icon">✓</span>
          <h3>{{ t('teamPage.roles.hiringManager') }}</h3>
          <p>{{ t('teamPage.permissions.interviewerDescription') }}</p>
          <span class="permission-label">{{ t('teamPage.permissions.limitedAccess') }}</span>
        </article>
        <article class="permission-card">
          <span class="role-icon viewer-icon">◉</span>
          <h3>{{ t('teamPage.roles.viewer') }}</h3>
          <p>{{ t('teamPage.permissions.viewerDescription') }}</p>
          <span class="permission-label">{{ t('teamPage.permissions.readOnly') }}</span>
        </article>
      </div>
    </section>

    <div v-if="showForm" class="modal-backdrop" @click.self="showForm = false">
      <form class="modal" @submit.prevent="saveMember">
        <button type="button" class="modal-close" @click="showForm = false">×</button>
        <div class="eyebrow">{{ t('teamPage.eyebrow') }}</div>
        <h2>{{ editingId !== null ? t('teamPage.editUser') : t('teamPage.newInvitation') }}</h2>
        <p class="subtitle">{{ t('teamPage.form.subtitle') }}</p>

        <label>
          {{ t('teamPage.form.name') }}
          <input v-model="form.name" required minlength="2" placeholder="Ad Soyad" />
        </label>

        <label>
          {{ t('teamPage.form.email') }}
          <input
            v-model="form.email"
            type="email"
            required
            placeholder="ornek@sirket.com"
            :disabled="editingId !== null"
          />
        </label>

        <label v-if="editingId === null">
          {{ t('teamPage.form.password') }}
          <input
            v-model="form.password"
            type="password"
            required
            minlength="8"
            autocomplete="new-password"
            :placeholder="t('teamPage.form.passwordPlaceholder')"
          />
        </label>

        <label>
          {{ t('teamPage.form.role') }}
          <select v-model="form.role">
            <option v-for="role in roleOptions" :key="role.value" :value="role.value">
              {{ role.label }}
            </option>
          </select>
        </label>

        <label>
          {{ t('teamPage.form.department') }}
          <select v-model="form.department_id">
            <option :value="null">{{ t('teamPage.form.department') }} atanmamış</option>
            <option v-for="department in departments" :key="department.id" :value="department.id">
              {{ department.name }}
            </option>
          </select>
        </label>

        <p v-if="errorMessage" class="page-error">{{ errorMessage }}</p>

        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showForm = false">
            {{ t('teamPage.cancel') }}
          </button>
          <button type="submit" class="button button-primary" :disabled="saving">
            {{ saving ? t('teamPage.saving') : editingId !== null ? t('teamPage.saveChanges') : t('teamPage.addUser') }}
          </button>
        </div>
      </form>
    </div>

    <div v-if="selected" class="modal-backdrop" @click.self="selected = null">
      <section class="modal detail-modal">
        <button class="modal-close" @click="selected = null">×</button>
        <div class="eyebrow">{{ t('teamPage.profile') }}</div>

        <div class="profile-heading">
          <span class="avatar large-avatar">{{ selected.initials }}</span>
          <div>
            <h2>{{ selected.name }}</h2>
            <p>{{ selected.email }}</p>
          </div>
        </div>

        <div class="detail-row">
          <span>{{ t('teamPage.form.role') }}</span
          ><strong>{{ selected.roleLabel }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('teamPage.form.department') }}</span
          ><strong>{{ selected.department }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('teamPage.accountStatus') }}</span
          ><strong>{{ selected.active ? t('teamPage.filters.active') : t('teamPage.filters.inactive') }}</strong>
        </div>
        <div class="detail-row">
          <span>{{ t('teamPage.table.createdAt') }}</span
          ><strong>{{ selected.lastActive }}</strong>
        </div>

        <div class="modal-actions">
          <button class="button button-light" @click="toggleStatus(selected)">
            {{ selected.active ? t('teamPage.deactivate') : t('teamPage.activate') }}
          </button>
          <button class="button button-primary" @click="editSelected">{{ t('teamPage.edit') }}</button>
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
.panel-heading p,
.permissions-heading p {
  color: var(--va-text-secondary);
  font-size: 13px;
  margin: 0;
}
.button {
  border: 0;
  border-radius: 8px;
  padding: 11px 14px;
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
  margin-bottom: 20px;
}
.stat-card,
.panel,
.permissions-panel {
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
.panel,
.permissions-panel {
  padding: 22px;
  margin-bottom: 18px;
}
.panel-heading,
.permissions-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 19px;
}
.panel-heading h2,
.permissions-heading h2 {
  font-size: 16px;
  margin: 0 0 5px;
}
.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 18px;
}
.toolbar select {
  min-width: 155px;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 10px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font-size: 11px;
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
  font-size: 9px;
  letter-spacing: 0.6px;
  color: var(--va-text-secondary);
  font-weight: 700;
  padding: 12px 10px;
  border-bottom: 1px solid var(--va-background-border);
}
td {
  font-size: 11px;
  padding: 13px 10px;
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
  font-size: 11px;
}
.person small {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.avatar {
  width: 35px;
  height: 35px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  flex: none;
  background: #eeeaff;
  color: #7668e8;
  font-size: 10px;
  font-weight: 750;
}
.role,
.status {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 20px;
  font-size: 9px;
  font-weight: 750;
}
.admin {
  background: #eeeaff;
  color: #7668e8;
}
.recruiter {
  background: #e5f8ee;
  color: #26945c;
}
.interviewer {
  background: #e8f2ff;
  color: #4388dc;
}
.viewer {
  background: #fff1e4;
  color: #d78a3d;
}
.status.active {
  background: #e5f8ee;
  color: #26945c;
}
.status.inactive {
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
.permission-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 13px;
}
.permission-card {
  border: 1px solid var(--va-background-border);
  border-radius: 10px;
  padding: 17px;
}
.role-icon {
  width: 37px;
  height: 37px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  font-size: 18px;
}
.admin-icon {
  background: #eeeaff;
  color: #7668e8;
}
.recruiter-icon {
  background: #e5f8ee;
  color: #26945c;
}
.interviewer-icon {
  background: #e8f2ff;
  color: #4388dc;
}
.viewer-icon {
  background: #fff1e4;
  color: #d78a3d;
}
.permission-card h3 {
  font-size: 13px;
  margin: 13px 0 7px;
}
.permission-card p {
  font-size: 10px;
  color: var(--va-text-secondary);
  line-height: 1.6;
  min-height: 46px;
  margin: 0 0 13px;
}
.permission-label {
  font-size: 9px;
  color: var(--va-text-secondary);
  font-weight: 700;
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
  width: min(470px, 100%);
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
.modal select {
  width: 100%;
  height: 40px;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 10px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font: inherit;
  font-weight: 400;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 9px;
  margin-top: 24px;
  flex-wrap: wrap;
}
.profile-heading {
  display: flex;
  align-items: center;
  gap: 13px;
  margin: 22px 0;
}
.profile-heading h2 {
  margin: 0 0 5px;
}
.profile-heading p {
  font-size: 11px;
  color: var(--va-text-secondary);
  margin: 0;
}
.large-avatar {
  width: 50px;
  height: 50px;
  font-size: 14px;
}
.detail-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 0;
  border-bottom: 1px solid var(--va-background-border);
  font-size: 11px;
}
.detail-row span {
  color: var(--va-text-secondary);
}
@media (max-width: 1000px) {
  .permission-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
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
  .toolbar select {
    height: 40px;
  }
  .panel,
  .permissions-panel {
    padding: 14px;
  }
  .permission-grid {
    grid-template-columns: 1fr;
  }
}
</style>
